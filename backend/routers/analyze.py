"""
Router — /analyze
POST /analyze/jd — Run the full 5-agent analysis pipeline (background).
GET  /analyze/status/{session_id} — Poll pipeline status.
"""

import asyncio
import json
import logging
import traceback
from uuid import UUID

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException
from sqlalchemy.orm import Session

from config import settings
from crew.orchestrator import InterviewOrchestrator
from database import get_db, SessionLocal
from models.schema import JDAnalyzeRequest, PipelineStatusResponse
from rag.chunker import chunk_text
from rag.store import store_chunks, retrieve_context
from services.jd_scraper import get_jd_text
from services.session_service import get_session_or_404, update_session

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/analyze", tags=["Analysis"])

# Shared orchestrator instance (one LLM connection, reused per request)
_orchestrator: InterviewOrchestrator = None


def get_orchestrator() -> InterviewOrchestrator:
    global _orchestrator
    if _orchestrator is None:
        _orchestrator = InterviewOrchestrator()
    return _orchestrator


# ── Background pipeline runner ─────────────────────────────────────────────────
async def _run_pipeline_background(session_id: UUID, jd_url: str, jd_text_input: str):
    """
    Run the full analysis pipeline asynchronously.
    Opens its own DB session so it isn't affected by the request-scoped
    session closing when the HTTP response is sent.
    Updates session status at each stage.
    """
    logger.info("[Pipeline] ====== STARTING SESSION %s ======", session_id)

    # Open a fresh, long-lived DB session for the entire background task
    db: Session = SessionLocal()
    logger.info("[Pipeline] Fresh DB session opened for background task.")

    try:
        # ── Step 1: Get JD text ───────────────────────────────────────────────
        logger.info("[Pipeline] Step 1: Marking session as 'analyzing' in DB.")
        update_session(db, session_id, status="analyzing")
        logger.info("[Pipeline] Step 1: DB status updated to 'analyzing'.")

        jd_text, jd_source = await get_jd_text(jd_url=jd_url, jd_text=jd_text_input)
        logger.info("[Pipeline] Step 1: JD fetched. Source=%s, Length=%d chars", jd_source, len(jd_text))

        # ── Step 2: Get resume text from session ──────────────────────────────
        logger.info("[Pipeline] Step 2: Fetching resume text from DB session.")
        session = get_session_or_404(db, session_id)
        resume_text = session.resume_text
        logger.info("[Pipeline] Step 2: Resume text fetched. Length=%d chars", len(resume_text or ""))

        update_session(db, session_id, jd_text=jd_text, jd_source=jd_source)

        # ── Step 3: Chunk + embed into ChromaDB ───────────────────────────────
        logger.info("[Pipeline] Step 3: Chunking and storing in ChromaDB.")
        session_id_str = str(session_id)

        resume_chunks = chunk_text(resume_text)
        jd_chunks     = chunk_text(jd_text)
        logger.info("[Pipeline] Step 3: Created %d resume chunks, %d JD chunks.",
                    len(resume_chunks), len(jd_chunks))

        store_chunks(resume_chunks, session_id=session_id_str, source="resume")
        store_chunks(jd_chunks,     session_id=session_id_str, source="jd")
        logger.info("[Pipeline] Step 3: ChromaDB storage complete.")

        # ── Step 4: Retrieve RAG context for Question Agent ───────────────────
        logger.info("[Pipeline] Step 4: Retrieving RAG context from ChromaDB.")
        rag_context = retrieve_context(
            query="technical skills experience projects",
            session_id=session_id_str,
            top_k=settings.rag_top_k,
        )
        logger.info("[Pipeline] Step 4: RAG context retrieved. Length=%d chars", len(rag_context or ""))

        # ── Step 5: Run pipeline crew ──────────────────────────────────────────
        logger.info("[Pipeline] Step 5: Handing off to CrewAI orchestrator...")
        orchestrator = get_orchestrator()
        pipeline_result = await orchestrator.run_pipeline(
            resume_text=resume_text,
            jd_text=jd_text,
            rag_context=rag_context,
        )
        logger.info("[Pipeline] Step 5: CrewAI pipeline returned. Keys: %s",
                    list(pipeline_result.keys()) if pipeline_result else "NONE")

        # DEBUG: Log a summary of each agent output
        for key, val in pipeline_result.items():
            if isinstance(val, dict):
                logger.debug("[Pipeline] Output[%s] keys: %s", key, list(val.keys()))
                # Flag if the LLM returned a parse_error fallback
                if "parse_error" in val:
                    logger.warning("[Pipeline] ⚠️  Output[%s] has parse_error! raw_output[:200]: %s",
                                   key, str(val.get("raw_output", ""))[:200])
            elif isinstance(val, list):
                logger.debug("[Pipeline] Output[%s]: list of %d items", key, len(val))

        # ── Step 6: Persist results ────────────────────────────────────────────
        logger.info("[Pipeline] Step 6: Writing results to DB and setting status='ready'.")
        update_session(
            db,
            session_id,
            status="ready",
            candidate_profile=pipeline_result["candidate_profile"],
            job_profile=pipeline_result["job_profile"],
            skill_gap=pipeline_result["skill_gap"],
            interview_plan=pipeline_result["interview_plan"],
            questions=pipeline_result["questions"],
        )
        logger.info("[Pipeline] Step 6: DB updated. Status is now 'ready'.")
        logger.info("[Pipeline] ====== SESSION %s COMPLETE ======", session_id)

    except Exception as e:
        logger.error(
            "[Pipeline] ❌ PIPELINE FAILED for session %s\n"
            "  Error type : %s\n"
            "  Error msg  : %s\n"
            "  Traceback  :\n%s",
            session_id,
            type(e).__name__,
            str(e),
            traceback.format_exc(),
        )
        try:
            update_session(db, session_id, status=f"error: {type(e).__name__}: {str(e)[:180]}")
            logger.info("[Pipeline] DB status updated to error state for session %s", session_id)
        except Exception as db_err:
            logger.error("[Pipeline] Could not even write error status to DB: %s", db_err)
    finally:
        # Always close the background-task-owned DB session
        db.close()
        logger.info("[Pipeline] DB session closed for session %s.", session_id)


# ── Endpoints ─────────────────────────────────────────────────────────────────
@router.post("/jd")
async def analyze_jd(
    request: JDAnalyzeRequest,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
):
    """
    Submit a Job Description (URL or text) and trigger the analysis pipeline.

    The pipeline runs in the background. Poll /analyze/status/{session_id}
    to check progress.
    """
    if not request.jd_url and not request.jd_text:
        raise HTTPException(status_code=400, detail="Provide either jd_url or jd_text.")

    session = get_session_or_404(db, request.session_id)

    if session.status not in ("pending",):
        raise HTTPException(
            status_code=409,
            detail=f"Session is already in state '{session.status}'. Cannot re-analyze.",
        )

    background_tasks.add_task(
        _run_pipeline_background,
        session_id=request.session_id,
        jd_url=request.jd_url,
        jd_text_input=request.jd_text,
        # NOTE: do NOT pass db here — the background task opens its own session
    )

    return {
        "session_id": request.session_id,
        "status": "analyzing",
        "message": "Pipeline started. Poll /analyze/status/{session_id} for progress.",
    }


@router.get("/status/{session_id}", response_model=PipelineStatusResponse)
def get_analysis_status(session_id: UUID, db: Session = Depends(get_db)):
    """
    Get current pipeline status and results (if complete).
    """
    session = get_session_or_404(db, session_id)

    return PipelineStatusResponse(
        session_id=session.id,
        status=session.status,
        candidate_profile=session.candidate_profile,
        job_profile=session.job_profile,
        skill_gap=session.skill_gap,
        interview_plan=session.interview_plan,
        questions=session.questions,
    )

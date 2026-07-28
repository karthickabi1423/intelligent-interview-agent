"""
Router — /interview
POST /interview/start  — Get the first interview question.
POST /interview/answer — Submit an answer, receive follow-up or next question.
"""

import json
import logging
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from crew.orchestrator import InterviewOrchestrator
from database import get_db
from models.schema import AnswerRequest, AnswerResponse, InterviewStartResponse
from services.session_service import (
    append_conversation_turn,
    get_session_or_404,
    update_session,
)

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/interview", tags=["Interview"])

# Shared orchestrator (same instance as analyze router)
_orchestrator: InterviewOrchestrator = None


def get_orchestrator() -> InterviewOrchestrator:
    global _orchestrator
    if _orchestrator is None:
        _orchestrator = InterviewOrchestrator()
    return _orchestrator


@router.post("/start", response_model=InterviewStartResponse)
def start_interview(session_id: UUID, db: Session = Depends(get_db)):
    """
    Initialize the interview session and return the first question.

    The session must be in 'ready' status (pipeline complete).
    """
    logger.info("[Interview Router] Starting interview for session: %s", session_id)

    session = get_session_or_404(db, session_id)

    if session.status != "ready":
        raise HTTPException(
            status_code=409,
            detail=f"Session is in state '{session.status}'. Analysis must be complete before starting the interview.",
        )

    questions = session.questions or []
    if not questions:
        raise HTTPException(status_code=500, detail="No questions found in session.")

    # Reset to first question
    update_session(db, session_id, status="interviewing", current_question_index=0)

    first_q = questions[0]
    logger.info("[Interview Router] Returning first question.")

    return InterviewStartResponse(
        session_id=session_id,
        question_number=1,
        total_questions=len(questions),
        question=first_q.get("question", ""),
        category=first_q.get("category", "technical"),
    )


@router.post("/answer", response_model=AnswerResponse)
async def submit_answer(request: AnswerRequest, db: Session = Depends(get_db)):
    """
    Submit an answer to the current question.

    The Interview Agent will:
    - Generate a follow-up if the answer is incomplete
    - Move to the next question if the answer is complete
    - Signal completion if all questions are answered

    When the interview is complete, automatically triggers Evaluation + Roadmap.
    """
    logger.info("[Interview Router] Answer received for session: %s", request.session_id)

    session = get_session_or_404(db, request.session_id)

    if session.status != "interviewing":
        raise HTTPException(
            status_code=409,
            detail=f"Session is not in interviewing state. Current status: {session.status}",
        )

    questions = session.questions or []
    current_index = session.current_question_index or 0
    current_q = questions[current_index]
    total_questions = len(questions)

    # ── Build conversation history string ────────────────────────────────────
    conversation_str = json.dumps(session.conversation or [], indent=2)

    # ── Run interview agent for this turn ─────────────────────────────────────
    orchestrator = get_orchestrator()
    turn_result = await orchestrator.run_interview_turn(
        current_question=current_q.get("question", ""),
        user_answer=request.answer,
        conversation_history=conversation_str,
        question_number=current_index + 1,
        total_questions=total_questions,
        questions_remaining=total_questions - current_index - 1,
    )

    action = turn_result.get("action", "next_question")
    response_text = turn_result.get("response_text", "")

    # ── Save this turn to conversation history ─────────────────────────────────
    turn_entry = {
        "question_number": current_index + 1,
        "question": current_q.get("question", ""),
        "category": current_q.get("category", "technical"),
        "answer": request.answer,
        "agent_response": response_text,
        "action": action,
    }
    append_conversation_turn(db, request.session_id, turn_entry)

    # ── Decide next state ──────────────────────────────────────────────────────
    if action == "follow_up":
        follow_up_q = turn_result.get("follow_up_question", "Can you elaborate further?")
        logger.info("[Interview Router] Follow-up question generated for Q%d.", current_index + 1)
        return AnswerResponse(
            type="follow_up",
            question_number=current_index + 1,
            total_questions=total_questions,
            question=follow_up_q,
            category=current_q.get("category", "technical"),
            is_complete=False,
        )

    elif action == "next_question":
        next_index = current_index + 1
        if next_index >= total_questions:
            # All questions done — trigger evaluation
            return await _finalize_interview(db, request.session_id, session, orchestrator)

        update_session(db, request.session_id, current_question_index=next_index)
        next_q = questions[next_index]
        transition = turn_result.get("transition_message", "")

        logger.info("[Interview Router] Moving to Q%d.", next_index + 1)
        return AnswerResponse(
            type="next_question",
            question_number=next_index + 1,
            total_questions=total_questions,
            question=next_q.get("question", ""),
            category=next_q.get("category", "technical"),
            is_complete=False,
        )

    elif action == "complete":
        return await _finalize_interview(db, request.session_id, session, orchestrator)

    # Fallback — treat as next_question
    next_index = current_index + 1
    if next_index >= total_questions:
        return await _finalize_interview(db, request.session_id, session, orchestrator)

    update_session(db, request.session_id, current_question_index=next_index)
    next_q = questions[next_index]
    return AnswerResponse(
        type="next_question",
        question_number=next_index + 1,
        total_questions=total_questions,
        question=next_q.get("question", ""),
        category=next_q.get("category", "technical"),
        is_complete=False,
    )


async def _finalize_interview(db: Session, session_id: UUID, session, orchestrator: InterviewOrchestrator) -> AnswerResponse:
    """
    Trigger Evaluation + Roadmap agents after interview completion.
    """
    logger.info("[Interview Router] All questions complete. Running evaluation.")

    update_session(db, session_id, status="evaluating")

    # Gather inputs for evaluation
    conversation_str = json.dumps(session.conversation or [], indent=2)
    missing_skills = ", ".join(
        (session.skill_gap or {}).get("missing_skills", [])
    )

    try:
        results = await orchestrator.run_evaluation(
            conversation=conversation_str,
            missing_skills=missing_skills,
        )
        update_session(
            db,
            session_id,
            status="completed",
            scorecard=results["scorecard"],
            roadmap=results["roadmap"],
        )
        logger.info("[Interview Router] Evaluation complete. Session completed.")
    except Exception as e:
        logger.error("[Interview Router] Evaluation failed: %s", e, exc_info=True)
        update_session(db, session_id, status="completed")

    return AnswerResponse(
        type="complete",
        is_complete=True,
        message="Interview complete! Your scorecard and learning roadmap are ready.",
    )

"""
Router — /results
GET /results/{session_id}/gap       — Skill gap analysis
GET /results/{session_id}/questions — Generated questions
GET /results/{session_id}/scorecard — Interview scorecard
GET /results/{session_id}/roadmap   — Learning roadmap
GET /results/{session_id}/full      — Complete session data
"""

import logging
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from database import get_db
from models.schema import RoadmapResponse, ScorecardResponse, SkillGapResponse
from services.session_service import get_session_or_404

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/results", tags=["Results"])


@router.get("/{session_id}/gap")
def get_skill_gap(session_id: UUID, db: Session = Depends(get_db)):
    """Return the skill gap analysis for a session."""
    session = get_session_or_404(db, session_id)

    if not session.skill_gap:
        raise HTTPException(status_code=404, detail="Skill gap analysis not yet available.")

    return {
        "session_id": session_id,
        "candidate_name": (session.candidate_profile or {}).get("name", "Candidate"),
        "role": (session.job_profile or {}).get("role", "Target Role"),
        **session.skill_gap,
    }


@router.get("/{session_id}/plan")
def get_interview_plan(session_id: UUID, db: Session = Depends(get_db)):
    """Return the interview plan for a session."""
    session = get_session_or_404(db, session_id)

    if not session.interview_plan:
        raise HTTPException(status_code=404, detail="Interview plan not yet available.")

    return {"session_id": session_id, **session.interview_plan}


@router.get("/{session_id}/questions")
def get_questions(session_id: UUID, db: Session = Depends(get_db)):
    """Return the generated interview questions."""
    session = get_session_or_404(db, session_id)

    if not session.questions:
        raise HTTPException(status_code=404, detail="Questions not yet generated.")

    return {
        "session_id": session_id,
        "total": len(session.questions),
        "questions": session.questions,
    }


@router.get("/{session_id}/scorecard")
def get_scorecard(session_id: UUID, db: Session = Depends(get_db)):
    """Return the interview scorecard (available after interview completion)."""
    session = get_session_or_404(db, session_id)

    if not session.scorecard:
        raise HTTPException(
            status_code=404,
            detail="Scorecard not yet available. Complete the interview first.",
        )

    return {"session_id": session_id, **session.scorecard}


@router.get("/{session_id}/roadmap")
def get_roadmap(session_id: UUID, db: Session = Depends(get_db)):
    """Return the personalized learning roadmap (available after interview completion)."""
    session = get_session_or_404(db, session_id)

    if not session.roadmap:
        raise HTTPException(
            status_code=404,
            detail="Roadmap not yet available. Complete the interview first.",
        )

    return {"session_id": session_id, **session.roadmap}


@router.get("/{session_id}/full")
def get_full_session(session_id: UUID, db: Session = Depends(get_db)):
    """Return complete session data — useful for debugging and the results page."""
    session = get_session_or_404(db, session_id)

    return {
        "session_id": str(session.id),
        "status": session.status,
        "resume_filename": session.resume_filename,
        "jd_source": session.jd_source,
        "candidate_profile": session.candidate_profile,
        "job_profile": session.job_profile,
        "skill_gap": session.skill_gap,
        "interview_plan": session.interview_plan,
        "questions": session.questions,
        "conversation": session.conversation,
        "scorecard": session.scorecard,
        "roadmap": session.roadmap,
        "current_question_index": session.current_question_index,
        "created_at": str(session.created_at),
    }

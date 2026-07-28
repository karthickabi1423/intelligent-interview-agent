"""
Session Service — CRUD operations for InterviewSession.
"""

import logging
from typing import Any, Dict, Optional
from uuid import UUID

from sqlalchemy.orm import Session

from models.session import InterviewSession

logger = logging.getLogger(__name__)


# ── Create ────────────────────────────────────────────────────────────────────
def create_session(db: Session, resume_filename: str, resume_text: str) -> InterviewSession:
    """Create a new interview session after resume upload."""
    session = InterviewSession(
        resume_filename=resume_filename,
        resume_text=resume_text,
        status="pending",
        current_question_index=0,
        conversation=[],
    )
    db.add(session)
    db.commit()
    db.refresh(session)
    logger.info("[Session Service] Created session: %s", session.id)
    return session


# ── Read ──────────────────────────────────────────────────────────────────────
def get_session(db: Session, session_id: UUID) -> Optional[InterviewSession]:
    """Fetch a session by ID. Returns None if not found."""
    return db.query(InterviewSession).filter(InterviewSession.id == session_id).first()


def get_session_or_404(db: Session, session_id: UUID) -> InterviewSession:
    """Fetch a session by ID. Raises ValueError if not found."""
    session = get_session(db, session_id)
    if not session:
        raise ValueError(f"Session {session_id} not found.")
    return session


# ── Update ────────────────────────────────────────────────────────────────────
def update_session(db: Session, session_id: UUID, **kwargs) -> InterviewSession:
    """
    Update one or more fields on a session.

    Usage:
        update_session(db, session_id, status="analyzing", candidate_profile={...})
    """
    session = get_session_or_404(db, session_id)

    for field, value in kwargs.items():
        if hasattr(session, field):
            setattr(session, field, value)
        else:
            logger.warning("[Session Service] Unknown field: %s", field)

    db.commit()
    db.refresh(session)
    return session


# ── Conversation helpers ───────────────────────────────────────────────────────
def append_conversation_turn(
    db: Session,
    session_id: UUID,
    turn: Dict[str, Any],
) -> InterviewSession:
    """
    Append a single Q&A turn to the conversation history.

    Args:
        turn: Dict with keys like 'question', 'answer', 'type', 'question_number'
    """
    session = get_session_or_404(db, session_id)

    # SQLAlchemy doesn't detect in-place JSONB mutations — use a copy
    conversation = list(session.conversation or [])
    conversation.append(turn)

    # Update via explicit assignment so SQLAlchemy tracks the change
    session.conversation = conversation
    db.commit()
    db.refresh(session)
    return session

"""
ORM Model — InterviewSession
One row per candidate interview session.
"""

import uuid

from sqlalchemy import Column, DateTime, Integer, String
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.sql import func

from database import Base


class InterviewSession(Base):
    __tablename__ = "interview_sessions"

    # ── Primary key ───────────────────────────────────────────────────────────
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)

    # ── Timestamps ────────────────────────────────────────────────────────────
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # ── File / source info ────────────────────────────────────────────────────
    resume_filename = Column(String(255), nullable=True)
    resume_text = Column(String, nullable=True)       # raw extracted text
    jd_source = Column(String(500), nullable=True)    # URL or "manual"
    jd_text = Column(String, nullable=True)           # raw JD text

    # ── Agent outputs (JSONB for flexible structure) ──────────────────────────
    candidate_profile = Column(JSONB, nullable=True)
    job_profile = Column(JSONB, nullable=True)
    skill_gap = Column(JSONB, nullable=True)
    interview_plan = Column(JSONB, nullable=True)
    questions = Column(JSONB, nullable=True)           # list of question dicts
    conversation = Column(JSONB, nullable=True, default=list)  # Q&A history
    scorecard = Column(JSONB, nullable=True)
    roadmap = Column(JSONB, nullable=True)

    # ── Session state ─────────────────────────────────────────────────────────
    status = Column(String(500), default="pending")
    # pending → analyzing → ready → interviewing → evaluating → completed
    current_question_index = Column(Integer, default=0)

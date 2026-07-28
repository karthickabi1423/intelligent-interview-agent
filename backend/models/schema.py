"""
Pydantic Schemas — Request and Response models for all API endpoints.
"""

from typing import Any, Dict, List, Optional
from uuid import UUID

from pydantic import BaseModel


# ── Upload ─────────────────────────────────────────────────────────────────────
class ResumeUploadResponse(BaseModel):
    session_id: UUID
    filename: str
    message: str


# ── JD Analysis ───────────────────────────────────────────────────────────────
class JDAnalyzeRequest(BaseModel):
    session_id: UUID
    jd_url: Optional[str] = None   # provide URL OR text
    jd_text: Optional[str] = None


class PipelineStatusResponse(BaseModel):
    session_id: UUID
    status: str
    candidate_profile: Optional[Dict[str, Any]] = None
    job_profile: Optional[Dict[str, Any]] = None
    skill_gap: Optional[Dict[str, Any]] = None
    interview_plan: Optional[Dict[str, Any]] = None
    questions: Optional[List[Dict[str, Any]]] = None


# ── Interview ─────────────────────────────────────────────────────────────────
class InterviewStartResponse(BaseModel):
    session_id: UUID
    question_number: int
    total_questions: int
    question: str
    category: str


class AnswerRequest(BaseModel):
    session_id: UUID
    answer: str


class AnswerResponse(BaseModel):
    type: str          # "follow_up" | "next_question" | "complete"
    question_number: Optional[int] = None
    total_questions: Optional[int] = None
    question: Optional[str] = None
    category: Optional[str] = None
    is_complete: bool = False
    message: Optional[str] = None  # used when type="complete"


# ── Results ───────────────────────────────────────────────────────────────────
class SkillGapResponse(BaseModel):
    match_score: int
    matched_skills: List[str]
    missing_skills: List[str]
    bonus_skills: List[str]


class ScorecardResponse(BaseModel):
    overall_score: int
    technical_score: int
    completeness_score: int
    communication_score: int
    per_question: List[Dict[str, Any]]
    summary: str


class RoadmapResponse(BaseModel):
    weak_areas: List[str]
    learning_plan: List[Dict[str, Any]]
    next_steps: List[str]


# ── Session status ────────────────────────────────────────────────────────────
class SessionStatusResponse(BaseModel):
    session_id: UUID
    status: str
    current_question_index: int

"""
Router — /upload
POST /upload/resume — Accept PDF or DOCX resume file, create a new session.
"""

import logging
import os
import tempfile
import uuid

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from sqlalchemy.orm import Session

from database import get_db
from models.schema import ResumeUploadResponse
from services.resume_parser import parse_resume
from services.session_service import create_session

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/upload", tags=["Upload"])

ALLOWED_EXTENSIONS = {".pdf", ".docx", ".doc"}
MAX_FILE_SIZE_MB = 10


@router.post("/resume", response_model=ResumeUploadResponse)
async def upload_resume(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
):
    """
    Upload a resume file (PDF or DOCX).

    Steps:
    1. Validate file type and size
    2. Save to a temporary file
    3. Extract text using resume_parser
    4. Create a new InterviewSession
    5. Return session_id for all subsequent calls
    """
    logger.info("[Upload Router] Received file: %s", file.filename)

    # ── Validate extension ─────────────────────────────────────────────────────
    ext = os.path.splitext(file.filename)[1].lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported file type '{ext}'. Please upload a PDF or DOCX file.",
        )

    # ── Read content ───────────────────────────────────────────────────────────
    content = await file.read()

    if len(content) > MAX_FILE_SIZE_MB * 1024 * 1024:
        raise HTTPException(
            status_code=413,
            detail=f"File too large. Maximum allowed size is {MAX_FILE_SIZE_MB} MB.",
        )

    # ── Save to temp file and parse ────────────────────────────────────────────
    with tempfile.NamedTemporaryFile(delete=False, suffix=ext) as tmp:
        tmp.write(content)
        tmp_path = tmp.name

    try:
        resume_text = parse_resume(tmp_path)
    except Exception as e:
        raise HTTPException(status_code=422, detail=f"Failed to parse resume: {e}")
    finally:
        os.unlink(tmp_path)  # clean up temp file

    if not resume_text.strip():
        raise HTTPException(status_code=422, detail="Could not extract text from the resume. Is the file readable?")

    # ── Create session ─────────────────────────────────────────────────────────
    session = create_session(db, resume_filename=file.filename, resume_text=resume_text)

    logger.info("[Upload Router] Session created: %s", session.id)

    return ResumeUploadResponse(
        session_id=session.id,
        filename=file.filename,
        message="Resume uploaded and parsed successfully. Use the session_id to proceed.",
    )

import logging
import os
from pathlib import Path

from fastapi import APIRouter, BackgroundTasks, File, HTTPException, Query, UploadFile
from fastapi.responses import FileResponse

from app.config import get_settings
from app.schemas.interview import InterviewListResponse, InterviewResponse, StatusResponse
from app.services.interview_service import (
    create_interview,
    get_interview,
    list_interviews,
    update_interview_status,
)
from app.tasks.transcription_task import run_transcription_pipeline

logger = logging.getLogger(__name__)
settings = get_settings()

router = APIRouter(prefix="/api/interviews", tags=["interviews"])

MAX_BYTES = settings.max_file_size_mb * 1024 * 1024


def _validate_file(file: UploadFile):
    ext = Path(file.filename).suffix.lower()
    if ext not in settings.allowed_extensions:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported file type '{ext}'. Allowed: {settings.allowed_extensions}",
        )


@router.post("/upload", response_model=InterviewResponse, status_code=201)
async def upload_interview(file: UploadFile = File(...)):
    """Upload an interview audio/video file."""
    _validate_file(file)

    # Peek at size (read into memory is acceptable for ≤100 MB)
    content = await file.read()
    if len(content) > MAX_BYTES:
        raise HTTPException(
            status_code=413,
            detail=f"File too large. Maximum allowed size is {settings.max_file_size_mb} MB.",
        )
    # Reset stream for service layer
    await file.seek(0)

    interview = await create_interview(file)
    return interview


@router.get("", response_model=InterviewListResponse)
async def get_interviews(
    search: str = Query("", description="Filter by filename"),
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
):
    """List all interviews with optional search."""
    return await list_interviews(search=search, skip=skip, limit=limit)


@router.get("/{interview_id}", response_model=InterviewResponse)
async def get_interview_detail(interview_id: str):
    """Get full details of a single interview."""
    interview = await get_interview(interview_id)
    if not interview:
        raise HTTPException(status_code=404, detail="Interview not found")
    return interview


@router.post("/{interview_id}/transcribe", response_model=StatusResponse)
async def trigger_transcription(interview_id: str, background_tasks: BackgroundTasks):
    """Start background transcription + AI analysis pipeline."""
    interview = await get_interview(interview_id)
    if not interview:
        raise HTTPException(status_code=404, detail="Interview not found")

    if interview["status"] == "processing":
        raise HTTPException(status_code=409, detail="Transcription already in progress")

    file_path = interview["file_path"]
    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="Audio file not found on server")

    background_tasks.add_task(run_transcription_pipeline, interview_id, file_path)
    return {"id": interview_id, "status": "processing", "message": "Transcription started"}


@router.get("/{interview_id}/status", response_model=StatusResponse)
async def get_interview_status(interview_id: str):
    """Get current processing status."""
    interview = await get_interview(interview_id)
    if not interview:
        raise HTTPException(status_code=404, detail="Interview not found")
    return {
        "id": interview_id,
        "status": interview["status"],
        "message": interview.get("error_message"),
    }


@router.get("/{interview_id}/download")
async def download_transcript(interview_id: str):
    """Download transcript as a plain-text file."""
    interview = await get_interview(interview_id)
    if not interview:
        raise HTTPException(status_code=404, detail="Interview not found")
    if not interview.get("transcript"):
        raise HTTPException(status_code=404, detail="Transcript not yet available")

    filename = f"transcript_{interview['original_name']}.txt"
    # Write temp file
    tmp_path = Path(settings.upload_dir) / filename
    tmp_path.write_text(interview["transcript"], encoding="utf-8")
    return FileResponse(str(tmp_path), media_type="text/plain", filename=filename)


@router.delete("/{interview_id}", status_code=204)
async def delete_interview(interview_id: str):
    """Delete an interview and its uploaded file."""
    from app.database import get_database
    from bson import ObjectId

    interview = await get_interview(interview_id)
    if not interview:
        raise HTTPException(status_code=404, detail="Interview not found")

    # Remove file
    file_path = Path(interview["file_path"])
    if file_path.exists():
        file_path.unlink()

    db = get_database()
    await db["interviews"].delete_one({"_id": ObjectId(interview_id)})

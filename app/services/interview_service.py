import os
import uuid
import logging
from datetime import datetime, timezone
from pathlib import Path

from bson import ObjectId
from fastapi import UploadFile

from app.config import get_settings
from app.database import get_database
from app.models.interview import InterviewModel, AIAnalysis

logger = logging.getLogger(__name__)
settings = get_settings()


def serialize_interview(doc: dict) -> dict:
    """Convert MongoDB document to serializable dict."""
    if doc is None:
        return None
    doc["id"] = str(doc.pop("_id"))
    return doc


async def save_upload_file(file: UploadFile) -> tuple[str, str, int]:
    """Save uploaded file to disk. Returns (filename, filepath, size)."""
    upload_dir = Path(settings.upload_dir)
    upload_dir.mkdir(parents=True, exist_ok=True)

    ext = Path(file.filename).suffix.lower()
    unique_name = f"{uuid.uuid4()}{ext}"
    file_path = upload_dir / unique_name

    content = await file.read()
    file_size = len(content)

    with open(file_path, "wb") as f:
        f.write(content)

    return unique_name, str(file_path), file_size


async def create_interview(file: UploadFile) -> dict:
    """Persist a new interview record."""
    filename, file_path, file_size = await save_upload_file(file)
    db = get_database()

    doc = {
        "filename": filename,
        "original_name": file.filename,
        "file_size": file_size,
        "file_path": file_path,
        "upload_date": datetime.now(timezone.utc),
        "status": "uploaded",
        "transcript": None,
        "ai_analysis": None,
        "created_at": datetime.now(timezone.utc),
        "updated_at": datetime.now(timezone.utc),
        "error_message": None,
    }

    result = await db["interviews"].insert_one(doc)
    doc["_id"] = result.inserted_id
    return serialize_interview(doc)


async def list_interviews(search: str = "", skip: int = 0, limit: int = 50) -> dict:
    """Return paginated list of interviews."""
    db = get_database()
    query = {}
    if search:
        query["original_name"] = {"$regex": search, "$options": "i"}

    total = await db["interviews"].count_documents(query)
    cursor = db["interviews"].find(query).sort("created_at", -1).skip(skip).limit(limit)
    interviews = [serialize_interview(doc) async for doc in cursor]
    return {"interviews": interviews, "total": total}


async def get_interview(interview_id: str) -> dict | None:
    """Fetch a single interview by id."""
    if not ObjectId.is_valid(interview_id):
        return None
    db = get_database()
    doc = await db["interviews"].find_one({"_id": ObjectId(interview_id)})
    return serialize_interview(doc) if doc else None


async def update_interview_status(interview_id: str, status: str, extra: dict = None):
    """Update status and optional fields."""
    db = get_database()
    update = {"status": status, "updated_at": datetime.now(timezone.utc)}
    if extra:
        update.update(extra)
    await db["interviews"].update_one(
        {"_id": ObjectId(interview_id)},
        {"$set": update},
    )

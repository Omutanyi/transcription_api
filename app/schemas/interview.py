from datetime import datetime
from typing import Optional
from pydantic import BaseModel


class AIAnalysisResponse(BaseModel):
    summary: Optional[str] = None
    sentiment: Optional[str] = None
    keywords: list[str] = []
    questions: list[str] = []


class InterviewResponse(BaseModel):
    id: str
    filename: str
    original_name: str
    file_size: int
    upload_date: datetime
    status: str
    transcript: Optional[str] = None
    ai_analysis: Optional[AIAnalysisResponse] = None
    created_at: datetime
    updated_at: datetime
    error_message: Optional[str] = None


class InterviewListResponse(BaseModel):
    interviews: list[InterviewResponse]
    total: int


class StatusResponse(BaseModel):
    id: str
    status: str
    message: Optional[str] = None


class TranscribeRequest(BaseModel):
    pass

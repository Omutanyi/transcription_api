from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field
from bson import ObjectId


class PyObjectId(ObjectId):
    @classmethod
    def __get_validators__(cls):
        yield cls.validate

    @classmethod
    def validate(cls, v, _info=None):
        if not ObjectId.is_valid(v):
            raise ValueError("Invalid ObjectId")
        return ObjectId(v)

    @classmethod
    def __get_pydantic_core_schema__(cls, source_type, handler):
        from pydantic_core import core_schema
        return core_schema.no_info_plain_validator_function(
            cls.validate,
            serialization=core_schema.to_string_ser_schema(),
        )


class AIAnalysis(BaseModel):
    summary: Optional[str] = None
    sentiment: Optional[str] = None
    keywords: list[str] = []
    questions: list[str] = []


class InterviewModel(BaseModel):
    id: Optional[PyObjectId] = Field(default=None, alias="_id")
    filename: str
    original_name: str
    file_size: int
    file_path: str
    upload_date: datetime = Field(default_factory=datetime.utcnow)
    status: str = "uploaded"  # uploaded, processing, completed, failed
    transcript: Optional[str] = None
    ai_analysis: Optional[AIAnalysis] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    error_message: Optional[str] = None

    model_config = {
        "populate_by_name": True,
        "arbitrary_types_allowed": True,
        "json_encoders": {ObjectId: str},
    }

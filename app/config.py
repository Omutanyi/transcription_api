from pydantic_settings import BaseSettings
from pydantic import field_validator
from functools import lru_cache
from pathlib import Path
from typing import Union

# Always resolve .env relative to this file's location (transcription_api/app/../.env)
ENV_FILE = Path(__file__).resolve().parent.parent / ".env"


class Settings(BaseSettings):
    mongodb_url: str = "mongodb://localhost:27017"
    database_name: str = "hr_interviews"
    openai_api_key: str = ""
    upload_dir: str = "./uploads"
    max_file_size_mb: int = 100
    allowed_extensions: list[str] = [".mp3", ".wav", ".mp4", ".mov", ".m4a", ".ogg", ".webm"]
    cors_origins: Union[str, list[str]] = ["http://localhost:5173", "http://localhost:3000"]

    @field_validator("cors_origins", mode="before")
    @classmethod
    def parse_cors_origins(cls, v):
        if isinstance(v, str):
            import json
            # Strip surrounding single quotes that some .env parsers preserve
            v = v.strip().strip("'").strip()
            if v.startswith("["):
                return json.loads(v)
            return [origin.strip() for origin in v.split(",") if origin.strip()]
        return v

    model_config = {
        "env_file": str(ENV_FILE),
        "env_file_encoding": "utf-8",
        "extra": "ignore",
    }


@lru_cache()
def get_settings() -> Settings:
    return Settings()

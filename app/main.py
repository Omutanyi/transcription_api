import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pathlib import Path

from app.config import get_settings
from app.database import connect_db, close_db
from app.routers.interviews import router as interviews_router

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(levelname)-8s  %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)
settings = get_settings()

# Resolve upload_dir to absolute path relative to the project root
PROJECT_ROOT = Path(__file__).resolve().parent.parent
upload_dir = Path(settings.upload_dir)
if not upload_dir.is_absolute():
    upload_dir = PROJECT_ROOT / upload_dir
upload_dir.mkdir(parents=True, exist_ok=True)

app = FastAPI(
    title="HR Interview Transcription API",
    description="Upload, transcribe and analyse HR interview recordings.",
    version="1.0.0",
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_origin_regex=r"http://(localhost|127\.0\.0\.1|102\.68\.78\.171)(:\d+)?",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["*"],
)


@app.on_event("startup")
async def startup():
    # Log masked URL to confirm .env loaded correctly
    url = settings.mongodb_url
    # masked = url[:30] + "..." if len(url) > 30 else url
    logger.info("Connecting to MongoDB: %s", url)
    try:
        await connect_db()
        logger.info("MongoDB connected ✓")
    except Exception as exc:
        logger.error("MongoDB connection FAILED: %s", exc)
        raise


@app.on_event("shutdown")
async def shutdown():
    logger.info("Closing MongoDB connection …")
    await close_db()


# Routers
app.include_router(interviews_router)


@app.get("/health", tags=["health"])
async def health_check():
    return {"status": "ok", "service": "HR Interview Transcription API"}

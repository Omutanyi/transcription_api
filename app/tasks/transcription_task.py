"""Background task for transcription + analysis pipeline."""
import logging

from app.config import get_settings
from app.services.interview_service import update_interview_status
from app.services.transcription_service import transcribe_audio
from app.services.analysis_service import analyse_transcript

logger = logging.getLogger(__name__)
settings = get_settings()


async def run_transcription_pipeline(interview_id: str, file_path: str):
    """Transcribe audio and run AI analysis; update MongoDB at each step."""
    logger.info("Starting transcription pipeline for interview %s", interview_id)

    # Mark as processing
    await update_interview_status(interview_id, "processing")

    try:
        # Step 1: Transcription
        transcript = await transcribe_audio(file_path, settings.openai_api_key)

        # Step 2: AI Analysis
        analysis = await analyse_transcript(transcript, settings.openai_api_key)

        await update_interview_status(
            interview_id,
            "completed",
            extra={
                "transcript": transcript,
                "ai_analysis": analysis,
            },
        )
        logger.info("Pipeline completed for interview %s", interview_id)

    except Exception as exc:
        logger.error("Pipeline failed for interview %s: %s", interview_id, exc)
        await update_interview_status(
            interview_id,
            "failed",
            extra={"error_message": str(exc)},
        )

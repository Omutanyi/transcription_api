"""
Transcription service using OpenAI Whisper API.
Falls back to a mock transcription if no API key is configured.
"""
import logging
import os
from pathlib import Path

logger = logging.getLogger(__name__)


async def transcribe_audio(file_path: str, api_key: str) -> str:
    """Transcribe audio file using OpenAI Whisper API."""
    if not api_key:
        logger.warning("No OpenAI API key configured – using mock transcription.")
        return _mock_transcription(file_path)

    try:
        import openai

        client = openai.AsyncOpenAI(api_key=api_key)
        with open(file_path, "rb") as audio_file:
            response = await client.audio.transcriptions.create(
                model="whisper-1",
                file=audio_file,
                response_format="text",
            )
        return response  # type: ignore[return-value]
    except Exception as exc:
        logger.error("Whisper transcription failed: %s", exc)
        raise


def _mock_transcription(file_path: str) -> str:
    filename = Path(file_path).name
    return (
        f"[Mock Transcript for {filename}]\n\n"
        "Interviewer: Can you tell me a bit about your background?\n\n"
        "Candidate: Sure! I have five years of experience in software engineering, "
        "primarily working with Python and React. I've led several full-stack projects "
        "and enjoy mentoring junior developers.\n\n"
        "Interviewer: What's your greatest strength?\n\n"
        "Candidate: I'd say problem-solving. I enjoy breaking down complex challenges "
        "into manageable pieces and iterating quickly.\n\n"
        "Interviewer: Do you have experience with cloud infrastructure?\n\n"
        "Candidate: Yes, I've worked extensively with AWS – EC2, S3, Lambda – and "
        "I'm comfortable with Docker and Kubernetes as well.\n\n"
        "Interviewer: Thank you, that's very helpful.\n\n"
        "Candidate: Thank you for the opportunity!"
    )

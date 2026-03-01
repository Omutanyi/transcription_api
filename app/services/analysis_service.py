"""
AI analysis service – uses OpenAI GPT to generate summary, sentiment,
keyword extraction and question/answer detection.
Falls back to a rule-based mock when no API key is present.
"""
import logging
import re

logger = logging.getLogger(__name__)

ANALYSIS_PROMPT = """You are an expert HR analyst. Analyse the following interview transcript and return a JSON object with exactly these keys:
- "summary": A concise 3-5 sentence summary of the interview.
- "sentiment": Overall sentiment of the candidate (Positive / Neutral / Negative) with a brief explanation.
- "keywords": A JSON array of up to 15 key skills, technologies, or competencies mentioned.
- "questions": A JSON array of the interviewer's questions detected in the transcript.

Transcript:
{transcript}

Return ONLY valid JSON, nothing else."""


async def analyse_transcript(transcript: str, api_key: str) -> dict:
    """Analyse transcript text. Returns dict with summary/sentiment/keywords/questions."""
    if not api_key:
        logger.warning("No OpenAI API key – using mock analysis.")
        return _mock_analysis(transcript)

    try:
        import openai
        import json

        client = openai.AsyncOpenAI(api_key=api_key)
        response = await client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {
                    "role": "user",
                    "content": ANALYSIS_PROMPT.format(transcript=transcript),
                }
            ],
            temperature=0.3,
        )
        raw = response.choices[0].message.content.strip()
        # Strip markdown code fences if present
        raw = re.sub(r"^```[a-z]*\n?", "", raw).rstrip("```").strip()
        return json.loads(raw)
    except Exception as exc:
        logger.error("AI analysis failed: %s", exc)
        raise


def _mock_analysis(transcript: str) -> dict:
    words = transcript.lower().split()
    tech_terms = [
        "python", "react", "aws", "docker", "kubernetes", "javascript",
        "typescript", "sql", "mongodb", "fastapi", "node", "cloud",
        "lambda", "s3", "ec2",
    ]
    keywords = [w for w in tech_terms if w in words][:10]
    if not keywords:
        keywords = ["communication", "problem-solving", "teamwork"]

    # Detect questions naively
    lines = transcript.split("\n")
    questions = [
        line.split(":", 1)[1].strip()
        for line in lines
        if "interviewer:" in line.lower() and "?" in line
    ]

    return {
        "summary": (
            "The candidate presented a strong technical background with experience "
            "in software engineering. They demonstrated clear communication skills "
            "and enthusiasm for the role. The interview covered both technical "
            "competencies and behavioural questions."
        ),
        "sentiment": (
            "Positive – The candidate responded confidently and positively throughout "
            "the interview, showing genuine interest in the position."
        ),
        "keywords": keywords or ["software engineering", "problem-solving", "cloud"],
        "questions": questions or ["Can you tell me about your background?"],
    }

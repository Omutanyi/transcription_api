# Interview Transcription API

A **FastAPI** backend that powers the Interview Transcription platform. It handles uploading HR interview recordings, running background transcription jobs via **OpenAI Whisper**, and generating AI-driven analysis of the transcripts.

## Features

- 📤 **File upload** — accepts audio/video files (`.mp3`, `.wav`, `.mp4`, `.mov`, `.m4a`, `.ogg`, `.webm`) up to 100 MB
- 🗄️ **MongoDB persistence** — stores interview metadata, status, transcripts, and analysis results
- 🎙️ **Transcription** — background pipeline using OpenAI Whisper (`whisper-1`); falls back to a mock transcript if no API key is set
- 🤖 **AI analysis** — generates structured insights from transcripts using the OpenAI Chat API
- 📖 **Auto-generated docs** — interactive Swagger UI at `/docs` and ReDoc at `/redoc`

## Tech Stack

| Layer | Technology |
|---|---|
| Framework | FastAPI 0.134 |
| Server | Uvicorn |
| Database | MongoDB 7 via Motor (async) |
| AI / Transcription | OpenAI Python SDK (Whisper + Chat) |
| Validation | Pydantic v2 + pydantic-settings |
| Containerisation | Docker + Docker Compose |

## Prerequisites

- **Docker & Docker Compose** (recommended), **or**
- **Python 3.12+** for running locally without Docker
- An **OpenAI API key** (optional — the API falls back to a mock transcription without one)

## Environment Variables

Create a `.env` file in the `transcription_api/` directory:

```env
MONGODB_URL=mongodb://localhost:27017
DATABASE_NAME=hr_interviews
OPENAI_API_KEY=sk-...          # optional — omit to use mock transcription
UPLOAD_DIR=./uploads
MAX_FILE_SIZE_MB=100
CORS_ORIGINS=["http://localhost:5173"]
```

## Running with Docker Compose (recommended)

```bash
cd transcription_api
docker compose up --build
```

This starts two services:
- **`api`** — FastAPI app on [http://localhost:8000](http://localhost:8000)
- **`mongodb`** — MongoDB 7 on port `27017`

To stop the services:

```bash
docker compose down
```

## Running Locally (without Docker)

### 1. Create and activate a virtual environment

```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS / Linux
source .venv/bin/activate
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Start MongoDB

Make sure a MongoDB instance is running on `localhost:27017` (or update `MONGODB_URL` in `.env`).

### 4. Start the development server

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

The API will be available at [http://localhost:8000](http://localhost:8000).

## API Endpoints

| Method | Path | Description |
|---|---|---|
| `POST` | `/api/interviews/upload` | Upload an interview recording |
| `GET` | `/api/interviews` | List all interviews (supports `search`, `skip`, `limit`) |
| `GET` | `/api/interviews/{id}` | Get details of a single interview |
| `POST` | `/api/interviews/{id}/transcribe` | Trigger background transcription + analysis |
| `GET` | `/api/interviews/{id}/file` | Download the original uploaded file |

Interactive docs are available at [http://localhost:8000/docs](http://localhost:8000/docs).

## Project Structure

```
transcription_api/
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
├── .env                    # local environment variables (not committed)
└── app/
    ├── main.py             # FastAPI app setup, CORS, lifecycle events
    ├── config.py           # Pydantic-settings configuration
    ├── database.py         # MongoDB connection (Motor)
    ├── dependencies.py     # Shared FastAPI dependencies
    ├── models/
    │   └── interview.py    # ODM model for the interviews collection
    ├── schemas/
    │   └── interview.py    # Pydantic request/response schemas
    ├── routers/
    │   └── interviews.py   # All /api/interviews routes
    ├── services/
    │   ├── interview_service.py      # CRUD operations
    │   ├── transcription_service.py  # OpenAI Whisper integration
    │   └── analysis_service.py       # OpenAI Chat analysis
    └── tasks/
        └── transcription_task.py     # Background task pipeline
```

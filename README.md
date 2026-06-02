# VerseLab

> Upload a beat. Drop your rough lyrics. Get a stronger version that fits the pocket.

VerseLab is an AI-assisted music creation workspace for independent rappers and songwriters. It analyzes beats, generates lyrics, measures rhyme and syllable density, and scores how well your lyrics fit your beat via the **FlowFit Engine**.

---

## Quick Start (Docker Compose)

```bash
cp .env.example .env
# Add your GOOGLE_API_KEY to .env (optional — app works in mock mode without it)

docker compose up --build
```

- Frontend: http://localhost:3000
- API: http://localhost:8000
- API docs: http://localhost:8000/docs

---

## Local Development (without Docker)

### Requirements

- Python 3.11+
- Node.js 20+
- PostgreSQL 15+
- Redis 7+

### Backend

```bash
cd apps/api
python -m venv .venv
source .venv/bin/activate     # Windows: .venv\Scripts\activate
pip install -r requirements.txt

cp ../../.env.example .env
# Edit .env with your database and Redis URLs

alembic upgrade head
uvicorn app.main:app --reload --port 8000
```

### Celery Worker (audio analysis)

```bash
cd apps/api
source .venv/bin/activate
celery -A app.workers.celery_app worker --loglevel=info
```

### Frontend

```bash
cd apps/web
npm install
NEXT_PUBLIC_API_URL=http://localhost:8000 npm run dev
```

---

## Running Tests

```bash
cd apps/api
source .venv/bin/activate
pytest tests/ -v
```

---

## Environment Variables

| Variable | Description | Default |
|---|---|---|
| `DATABASE_URL` | PostgreSQL connection string | `postgresql://postgres:postgres@localhost:5432/verselab` |
| `REDIS_URL` | Redis connection string | `redis://localhost:6379/0` |
| `JWT_SECRET` | Secret for JWT signing | `change-me` |
| `GOOGLE_API_KEY` | Google Gemini API key (optional) | — |
| `GOOGLE_MODEL` | Gemini model to use | `gemini-3.5-flash` |
| `STORAGE_BACKEND` | `local` or `s3` | `local` |
| `LOCAL_STORAGE_PATH` | Path for local audio storage | `./storage` |

If `GOOGLE_API_KEY` is not set, the app runs in **mock mode** — all AI features return realistic placeholder lyrics.

---

## Architecture

```
apps/
  api/          FastAPI backend (Python)
  web/          Next.js frontend (TypeScript)

Key backend modules:
  services/audio_analysis_service.py   librosa BPM + key + beat detection
  services/syllable_service.py         CMU dict + heuristic syllable counting
  services/rhyme_analysis_service.py   phoneme-based rhyme clustering
  services/flowfit_service.py          FlowFit Engine scoring algorithm
  services/lyric_generation_service.py Gemini lyric generation + mock fallback
  services/export_service.py           TXT + JSON export
```

---

## Feature Checklist (MVP)

- [x] User signup and login (JWT auth)
- [x] Project creation, editing, deletion
- [x] Beat upload (MP3, WAV, M4A, FLAC — up to 50 MB)
- [x] BPM + key + section detection (librosa)
- [x] Waveform display (Wavesurfer.js)
- [x] Bar-by-bar lyrics editor
- [x] AI lyric generation (verse, hook, bridge)
- [x] AI lyric rewrite
- [x] Syllable estimation per bar
- [x] Rhyme group detection (CMU Pronouncing Dictionary)
- [x] FlowFit Engine scoring (density + rhyme + breathability)
- [x] Bar-level FlowFit feedback
- [x] TXT and JSON export
- [x] Mock AI mode (works without Gemini key)
- [x] Docker Compose setup

---

## FlowFit Engine

The FlowFit Engine scores how well a lyric section fits a beat.

**Verse scoring weights:**
- Syllable density: 45%
- Rhyme placement: 30%
- Breathability: 25%

**Hook scoring weights:**
- Density fit: 30%
- Repetition: 30%
- Rhyme placement: 20%
- Breathability: 20%

Flow modes: Slow (6–10 syl/bar) · Standard (10–14) · Double-time (14–22)

---

## Safety

VerseLab does not allow specific artist imitation. Genre controls use descriptive tags (e.g. "dark melodic trap", "reflective boom bap") rather than artist names. All AI-generated exports include a contribution disclosure.

---

## Tech Stack

| Layer | Technology |
|---|---|
| Frontend | Next.js 15, TypeScript, Tailwind CSS, Wavesurfer.js |
| Backend | FastAPI, Python 3.11, SQLModel, Alembic |
| Database | PostgreSQL 15 |
| Queue | Celery + Redis |
| Audio analysis | librosa |
| Lyric analysis | pronouncing (CMU Pronouncing Dictionary) |
| AI | Google Gemini API (`gemini-3.5-flash`) with mock fallback |
| Storage | Local filesystem (S3-configurable) |

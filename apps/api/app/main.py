from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pathlib import Path

from app.config import settings
from app.routes import auth, projects, audio, lyrics, flowfit, export

app = FastAPI(
    title="VerseLab API",
    version="0.1.0",
    description="AI-assisted music creation workspace",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(projects.router)
app.include_router(audio.router)
app.include_router(lyrics.router)
app.include_router(flowfit.router)
app.include_router(export.router)

# Serve uploaded audio files for waveform display
storage_path = Path(settings.local_storage_path)
storage_path.mkdir(parents=True, exist_ok=True)
app.mount("/storage", StaticFiles(directory=str(storage_path)), name="storage")


@app.get("/health")
def health():
    return {"status": "ok", "version": "0.1.0"}

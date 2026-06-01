from fastapi import UploadFile, HTTPException
from app.config import settings

ALLOWED_MIME_TYPES = {
    "audio/mpeg",
    "audio/mp3",
    "audio/wav",
    "audio/x-wav",
    "audio/wave",
    "audio/mp4",
    "audio/x-m4a",
    "audio/flac",
    "audio/x-flac",
}

ALLOWED_EXTENSIONS = {".mp3", ".wav", ".m4a", ".flac"}


def validate_audio_file(file: UploadFile) -> None:
    if file.content_type and file.content_type not in ALLOWED_MIME_TYPES:
        ext = "." + (file.filename or "").rsplit(".", 1)[-1].lower()
        if ext not in ALLOWED_EXTENSIONS:
            raise HTTPException(
                status_code=400,
                detail=f"Unsupported file type: {file.content_type}. Allowed: mp3, wav, m4a, flac",
            )


async def check_file_size(file: UploadFile) -> bytes:
    content = await file.read()
    if len(content) > settings.max_audio_size_bytes:
        raise HTTPException(
            status_code=413,
            detail=f"File too large. Maximum size is {settings.max_audio_size_bytes // (1024*1024)} MB.",
        )
    return content

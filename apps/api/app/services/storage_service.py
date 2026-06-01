import os
import uuid
from pathlib import Path
from app.config import settings


def _local_storage_path() -> Path:
    path = Path(settings.local_storage_path)
    path.mkdir(parents=True, exist_ok=True)
    return path


def save_file(content: bytes, original_filename: str) -> str:
    ext = Path(original_filename).suffix.lower()
    unique_name = f"{uuid.uuid4()}{ext}"

    if settings.storage_backend == "local":
        dest = _local_storage_path() / unique_name
        dest.write_bytes(content)
        return str(dest)

    raise NotImplementedError(f"Storage backend '{settings.storage_backend}' not implemented")


def get_file_path(storage_url: str) -> str:
    return storage_url


def delete_file(storage_url: str) -> None:
    if settings.storage_backend == "local":
        path = Path(storage_url)
        if path.exists():
            path.unlink()

from celery import Celery
from app.config import settings

celery_app = Celery(
    "verselab",
    broker=settings.redis_url,
    backend=settings.redis_url,
    include=["app.workers.audio_jobs"],
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    task_track_started=True,
    worker_prefetch_multiplier=1,
)

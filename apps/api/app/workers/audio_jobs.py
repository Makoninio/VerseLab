from uuid import UUID
from app.workers.celery_app import celery_app


@celery_app.task(bind=True, max_retries=2)
def analyze_audio_job(self, audio_id: str):
    from sqlmodel import Session
    from app.database import engine
    from app.models.audio import AudioFile, AudioAnalysis
    from app.services.audio_analysis_service import analyze_audio

    with Session(engine) as session:
        audio = session.get(AudioFile, UUID(audio_id))
        if not audio:
            return

        audio.analysis_status = "processing"
        session.add(audio)
        session.commit()

        try:
            result = analyze_audio(audio.storage_url)

            audio.duration_seconds = result.get("duration_seconds")
            audio.analysis_status = "done"
            session.add(audio)

            existing = session.exec(
                __import__("sqlmodel", fromlist=["select"]).select(AudioAnalysis)
                .where(AudioAnalysis.audio_id == audio.id)
            ).first()
            if existing:
                session.delete(existing)
                session.commit()

            analysis = AudioAnalysis(
                audio_id=audio.id,
                bpm=result.get("bpm"),
                estimated_key=result.get("estimated_key"),
                beat_timestamps=result.get("beat_timestamps"),
                downbeat_estimates=result.get("downbeat_estimates"),
                energy_curve=result.get("energy_curve"),
                suggested_sections=result.get("suggested_sections"),
            )
            session.add(analysis)
            session.commit()

        except Exception as exc:
            audio.analysis_status = "failed"
            session.add(audio)
            session.commit()
            raise self.retry(exc=exc, countdown=10)

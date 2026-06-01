from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlmodel import Session, select
from typing import Optional
from uuid import UUID

from app.database import get_session
from app.models.audio import AudioFile, AudioAnalysis
from app.models.project import Project
from app.models.user import User
from app.schemas.audio_schema import AudioFileResponse, AudioAnalysisResponse
from app.services.auth_service import get_current_user
from app.services import storage_service
from app.utils.file_validation import validate_audio_file, check_file_size

router = APIRouter(tags=["audio"])


@router.post("/projects/{project_id}/audio", response_model=AudioFileResponse)
async def upload_audio(
    project_id: UUID,
    file: UploadFile = File(...),
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user),
):
    project = session.get(Project, project_id)
    if not project or project.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="Project not found")

    validate_audio_file(file)
    content = await check_file_size(file)

    storage_url = storage_service.save_file(content, file.filename or "audio.mp3")

    audio_file = AudioFile(
        project_id=project_id,
        storage_url=storage_url,
        original_filename=file.filename,
        mime_type=file.content_type,
        analysis_status="pending",
    )
    session.add(audio_file)
    session.commit()
    session.refresh(audio_file)

    # Enqueue analysis job
    try:
        from app.workers.audio_jobs import analyze_audio_job
        analyze_audio_job.delay(str(audio_file.id))
    except Exception:
        # If Celery not available, run synchronously
        _run_analysis_sync(audio_file.id, storage_url, session)

    return audio_file


def _run_analysis_sync(audio_id: UUID, file_path: str, session: Session):
    try:
        from app.services.audio_analysis_service import analyze_audio
        result = analyze_audio(file_path)
        audio = session.get(AudioFile, audio_id)
        if audio:
            audio.duration_seconds = result.get("duration_seconds")
            audio.analysis_status = "done"
            session.add(audio)
            analysis = AudioAnalysis(
                audio_id=audio_id,
                bpm=result.get("bpm"),
                estimated_key=result.get("estimated_key"),
                beat_timestamps=result.get("beat_timestamps"),
                downbeat_estimates=result.get("downbeat_estimates"),
                energy_curve=result.get("energy_curve"),
                suggested_sections=result.get("suggested_sections"),
            )
            session.add(analysis)
            session.commit()
    except Exception as e:
        audio = session.get(AudioFile, audio_id)
        if audio:
            audio.analysis_status = "failed"
            session.add(audio)
            session.commit()


@router.get("/projects/{project_id}/audio", response_model=Optional[AudioFileResponse])
def get_project_audio(
    project_id: UUID,
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user),
):
    project = session.get(Project, project_id)
    if not project or project.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="Project not found")
    audio = session.exec(
        select(AudioFile).where(AudioFile.project_id == project_id).order_by(AudioFile.created_at.desc())
    ).first()
    return audio


@router.get("/audio/{audio_id}/analysis", response_model=Optional[AudioAnalysisResponse])
def get_audio_analysis(
    audio_id: UUID,
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user),
):
    audio = session.get(AudioFile, audio_id)
    if not audio:
        raise HTTPException(status_code=404, detail="Audio not found")
    project = session.get(Project, audio.project_id)
    if not project or project.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Forbidden")

    analysis = session.exec(
        select(AudioAnalysis).where(AudioAnalysis.audio_id == audio_id)
    ).first()
    return analysis


@router.post("/audio/{audio_id}/reanalyze")
def reanalyze_audio(
    audio_id: UUID,
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user),
):
    audio = session.get(AudioFile, audio_id)
    if not audio:
        raise HTTPException(status_code=404, detail="Audio not found")
    project = session.get(Project, audio.project_id)
    if not project or project.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Forbidden")

    audio.analysis_status = "pending"
    session.add(audio)
    session.commit()

    try:
        from app.workers.audio_jobs import analyze_audio_job
        analyze_audio_job.delay(str(audio_id))
    except Exception:
        _run_analysis_sync(audio_id, audio.storage_url, session)

    return {"message": "Analysis queued"}

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import PlainTextResponse
from sqlmodel import Session, select
from uuid import UUID, uuid4
from datetime import datetime

from app.database import get_session
from app.models.lyrics import LyricSection
from app.models.project import Project
from app.models.user import User
from app.schemas.export_schema import ExportRequest, ExportResponse
from app.services.auth_service import get_current_user
from app.services.export_service import export_txt, export_json

router = APIRouter(tags=["export"])


@router.post("/projects/{project_id}/export", response_model=ExportResponse)
def create_export(
    project_id: UUID,
    body: ExportRequest,
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user),
):
    project = session.get(Project, project_id)
    if not project or project.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="Project not found")

    sections = session.exec(
        select(LyricSection)
        .where(LyricSection.project_id == project_id)
        .order_by(LyricSection.position)
    ).all()

    project_dict = {
        "id": str(project.id),
        "title": project.title,
        "genre": project.genre,
        "subgenre": project.subgenre,
        "mood": project.mood,
        "bpm": project.bpm,
        "musical_key": project.musical_key,
    }
    sections_list = [
        {
            "section_type": s.section_type,
            "title": s.title,
            "position": s.position,
            "lyrics": s.lyrics,
            "notes": s.notes,
            "performance_suggestions": s.performance_suggestions,
            "ai_generated": s.ai_generated,
        }
        for s in sections
    ]

    if body.format == "json":
        content = export_json(project_dict, sections_list)
    else:
        content = export_txt(project_dict, sections_list)

    return ExportResponse(
        export_id=uuid4(),
        project_id=project_id,
        format=body.format,
        content=content,
        created_at=datetime.utcnow(),
    )

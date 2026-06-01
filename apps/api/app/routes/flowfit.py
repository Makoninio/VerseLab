from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, select
from uuid import UUID

from app.database import get_session
from app.models.analysis import FlowFitResult
from app.models.lyrics import LyricSection
from app.models.project import Project
from app.models.user import User
from app.schemas.flowfit_schema import FlowFitRequest, FlowFitResponse
from app.services.auth_service import get_current_user
from app.services.flowfit_service import calculate_flowfit_score

router = APIRouter(tags=["flowfit"])


@router.post("/projects/{project_id}/flowfit/analyze", response_model=FlowFitResponse)
def run_flowfit(
    project_id: UUID,
    body: FlowFitRequest,
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user),
):
    project = session.get(Project, project_id)
    if not project or project.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="Project not found")

    section = session.get(LyricSection, body.lyric_section_id)
    if not section or section.project_id != project_id:
        raise HTTPException(status_code=404, detail="Lyric section not found")

    bpm = project.bpm or 120.0
    result = calculate_flowfit_score(
        lyrics=section.lyrics,
        bpm=bpm,
        section_type=section.section_type,
        flow_mode=body.flow_mode,
    )

    flowfit = FlowFitResult(
        project_id=project_id,
        lyric_section_id=section.id,
        overall_score=result["overall_score"],
        bar_scores=result["bar_scores"],
        global_feedback=result["global_feedback"],
    )
    session.add(flowfit)
    session.commit()
    session.refresh(flowfit)
    return flowfit


@router.get("/projects/{project_id}/flowfit/latest", response_model=FlowFitResponse)
def get_latest_flowfit(
    project_id: UUID,
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user),
):
    project = session.get(Project, project_id)
    if not project or project.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="Project not found")

    result = session.exec(
        select(FlowFitResult)
        .where(FlowFitResult.project_id == project_id)
        .order_by(FlowFitResult.created_at.desc())
    ).first()

    if not result:
        raise HTTPException(status_code=404, detail="No FlowFit results found")
    return result

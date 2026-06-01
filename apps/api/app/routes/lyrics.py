from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, select
from typing import List
from uuid import UUID
from datetime import datetime

from app.database import get_session
from app.models.lyrics import LyricSection, LyricAnalysis
from app.models.project import Project
from app.models.user import User
from app.schemas.lyrics_schema import (
    LyricSectionCreate, LyricSectionUpdate, LyricSectionResponse,
    GenerateLyricsRequest, RewriteLyricsRequest, AnalyzeLyricsRequest,
    LyricAnalysisResponse,
)
from app.services.auth_service import get_current_user
from app.services import lyric_generation_service, syllable_service, rhyme_analysis_service

router = APIRouter(tags=["lyrics"])


def _get_project_or_404(project_id: UUID, user_id: UUID, session: Session) -> Project:
    project = session.get(Project, project_id)
    if not project or project.user_id != user_id:
        raise HTTPException(status_code=404, detail="Project not found")
    return project


@router.get("/projects/{project_id}/lyrics", response_model=List[LyricSectionResponse])
def list_lyric_sections(
    project_id: UUID,
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user),
):
    _get_project_or_404(project_id, current_user.id, session)
    sections = session.exec(
        select(LyricSection)
        .where(LyricSection.project_id == project_id)
        .order_by(LyricSection.position)
    ).all()
    return sections


@router.patch("/projects/{project_id}/lyrics/{section_id}", response_model=LyricSectionResponse)
def update_lyric_section(
    project_id: UUID,
    section_id: UUID,
    body: LyricSectionUpdate,
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user),
):
    _get_project_or_404(project_id, current_user.id, session)
    section = session.get(LyricSection, section_id)
    if not section or section.project_id != project_id:
        raise HTTPException(status_code=404, detail="Section not found")

    data = body.model_dump(exclude_unset=True)
    if "lyrics" in data and data["lyrics"] is not None:
        data["lyrics"] = [line.model_dump() if hasattr(line, 'model_dump') else line for line in data["lyrics"]]

    for field, value in data.items():
        setattr(section, field, value)
    section.updated_at = datetime.utcnow()
    session.add(section)
    session.commit()
    session.refresh(section)
    return section


@router.post("/projects/{project_id}/lyrics/generate", response_model=LyricSectionResponse)
def generate_lyrics(
    project_id: UUID,
    body: GenerateLyricsRequest,
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user),
):
    project = _get_project_or_404(project_id, current_user.id, session)

    result = lyric_generation_service.generate_lyrics(
        section_type=body.section_type,
        genre=project.genre or "hip-hop",
        subgenre=project.subgenre,
        mood=project.mood or [],
        bpm=project.bpm or 120.0,
        key=project.musical_key,
        theme=body.theme,
        line_count=body.line_count,
        explicit_allowed=body.explicit_allowed,
        instructions=body.instructions,
    )

    lyrics_data = result.get("lyrics", [])
    if lyrics_data and hasattr(lyrics_data[0], 'model_dump'):
        lyrics_data = [line.model_dump() for line in lyrics_data]

    existing_count = session.exec(
        select(LyricSection).where(LyricSection.project_id == project_id)
    ).all()

    section = LyricSection(
        project_id=project_id,
        section_type=body.section_type,
        title=result.get("title"),
        position=len(existing_count),
        lyrics=lyrics_data,
        ai_generated=True,
        notes=result.get("notes"),
        performance_suggestions=result.get("performance_suggestions"),
    )
    session.add(section)
    session.commit()
    session.refresh(section)
    return section


@router.post("/projects/{project_id}/lyrics/rewrite", response_model=LyricSectionResponse)
def rewrite_lyrics(
    project_id: UUID,
    body: RewriteLyricsRequest,
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user),
):
    project = _get_project_or_404(project_id, current_user.id, session)
    section = session.get(LyricSection, body.section_id)
    if not section or section.project_id != project_id:
        raise HTTPException(status_code=404, detail="Section not found")

    result = lyric_generation_service.rewrite_lyrics(
        lyrics=section.lyrics,
        section_type=section.section_type,
        genre=project.genre or "hip-hop",
        mood=project.mood or [],
        bpm=project.bpm or 120.0,
        instructions=body.instructions,
        explicit_allowed=body.explicit_allowed,
    )

    existing_count = session.exec(
        select(LyricSection).where(LyricSection.project_id == project_id)
    ).all()

    new_section = LyricSection(
        project_id=project_id,
        section_type=section.section_type,
        title=result.get("title", "Rewrite"),
        position=len(existing_count),
        lyrics=result.get("lyrics", []),
        ai_generated=True,
        notes=result.get("notes"),
        performance_suggestions=result.get("performance_suggestions"),
    )
    session.add(new_section)
    session.commit()
    session.refresh(new_section)
    return new_section


@router.post("/projects/{project_id}/lyrics/analyze", response_model=LyricAnalysisResponse)
def analyze_lyrics(
    project_id: UUID,
    body: AnalyzeLyricsRequest,
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user),
):
    _get_project_or_404(project_id, current_user.id, session)
    section = session.get(LyricSection, body.section_id)
    if not section or section.project_id != project_id:
        raise HTTPException(status_code=404, detail="Section not found")

    syllable_counts = syllable_service.estimate_syllables_section(section.lyrics)
    rhyme_data = rhyme_analysis_service.analyze_rhymes(section.lyrics)

    # Remove old analysis if any
    existing = session.exec(
        select(LyricAnalysis).where(LyricAnalysis.lyric_section_id == section.id)
    ).first()
    if existing:
        session.delete(existing)

    analysis = LyricAnalysis(
        lyric_section_id=section.id,
        syllable_counts=syllable_counts,
        rhyme_groups=rhyme_data,
        rhyme_density=rhyme_data.get("rhyme_density"),
        readability_score=None,
    )
    session.add(analysis)
    session.commit()
    session.refresh(analysis)
    return analysis

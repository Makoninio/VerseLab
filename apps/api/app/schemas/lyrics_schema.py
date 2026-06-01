from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from uuid import UUID
from datetime import datetime


class LyricLine(BaseModel):
    bar_number: int
    text: str
    syllable_count: Optional[int] = None
    rhyme_group: Optional[str] = None


class LyricSectionCreate(BaseModel):
    section_type: str
    title: Optional[str] = None
    position: int = 0
    lyrics: List[LyricLine]
    ai_generated: bool = False
    notes: Optional[List[str]] = None
    performance_suggestions: Optional[List[str]] = None


class LyricSectionUpdate(BaseModel):
    section_type: Optional[str] = None
    title: Optional[str] = None
    position: Optional[int] = None
    lyrics: Optional[List[LyricLine]] = None
    notes: Optional[List[str]] = None
    performance_suggestions: Optional[List[str]] = None


class LyricSectionResponse(BaseModel):
    id: UUID
    project_id: UUID
    section_type: str
    title: Optional[str]
    position: int
    lyrics: List[Dict[str, Any]]
    ai_generated: bool
    notes: Optional[List[str]]
    performance_suggestions: Optional[List[str]]
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class GenerateLyricsRequest(BaseModel):
    section_type: str = "verse"
    line_count: int = 16
    theme: Optional[str] = None
    explicit_allowed: bool = False
    instructions: Optional[str] = None


class RewriteLyricsRequest(BaseModel):
    section_id: UUID
    instructions: Optional[str] = None
    explicit_allowed: bool = False


class AnalyzeLyricsRequest(BaseModel):
    section_id: UUID


class LyricAnalysisResponse(BaseModel):
    id: UUID
    lyric_section_id: UUID
    syllable_counts: Optional[List[Dict[str, Any]]]
    rhyme_groups: Optional[Dict[str, Any]]
    rhyme_density: Optional[float]
    readability_score: Optional[float]
    created_at: datetime

    class Config:
        from_attributes = True

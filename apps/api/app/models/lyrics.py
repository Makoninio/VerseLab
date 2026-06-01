from sqlmodel import SQLModel, Field, Column
from sqlalchemy import JSON
from typing import Optional, List, Dict, Any
from uuid import uuid4, UUID
from datetime import datetime


class LyricSection(SQLModel, table=True):
    __tablename__ = "lyric_sections"

    id: UUID = Field(default_factory=uuid4, primary_key=True)
    project_id: UUID = Field(foreign_key="projects.id", index=True)
    section_type: str  # verse, hook, bridge, adlib, intro, outro
    title: Optional[str] = None
    position: int = 0
    lyrics: List[Dict[str, Any]] = Field(sa_column=Column(JSON))
    ai_generated: bool = False
    notes: Optional[List[str]] = Field(default=None, sa_column=Column(JSON))
    performance_suggestions: Optional[List[str]] = Field(default=None, sa_column=Column(JSON))
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)


class LyricAnalysis(SQLModel, table=True):
    __tablename__ = "lyric_analysis"

    id: UUID = Field(default_factory=uuid4, primary_key=True)
    lyric_section_id: UUID = Field(foreign_key="lyric_sections.id", index=True)
    syllable_counts: Optional[List[Dict[str, Any]]] = Field(default=None, sa_column=Column(JSON))
    rhyme_groups: Optional[Dict[str, Any]] = Field(default=None, sa_column=Column(JSON))
    rhyme_density: Optional[float] = None
    readability_score: Optional[float] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)

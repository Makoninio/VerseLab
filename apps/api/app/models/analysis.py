from sqlmodel import SQLModel, Field, Column
from sqlalchemy import JSON
from typing import Optional, List, Dict, Any
from uuid import uuid4, UUID
from datetime import datetime


class FlowFitResult(SQLModel, table=True):
    __tablename__ = "flowfit_results"

    id: UUID = Field(default_factory=uuid4, primary_key=True)
    project_id: UUID = Field(foreign_key="projects.id", index=True)
    lyric_section_id: UUID = Field(foreign_key="lyric_sections.id", index=True)
    overall_score: float
    bar_scores: List[Dict[str, Any]] = Field(sa_column=Column(JSON))
    global_feedback: List[str] = Field(sa_column=Column(JSON))
    created_at: datetime = Field(default_factory=datetime.utcnow)

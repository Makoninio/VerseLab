from sqlmodel import SQLModel, Field, Column
from sqlalchemy import JSON
from typing import Optional, List, Dict, Any
from uuid import uuid4, UUID
from datetime import datetime


class AudioFile(SQLModel, table=True):
    __tablename__ = "audio_files"

    id: UUID = Field(default_factory=uuid4, primary_key=True)
    project_id: UUID = Field(foreign_key="projects.id", index=True)
    storage_url: str
    original_filename: Optional[str] = None
    duration_seconds: Optional[float] = None
    mime_type: Optional[str] = None
    analysis_status: str = Field(default="pending")  # pending, processing, done, failed
    created_at: datetime = Field(default_factory=datetime.utcnow)


class AudioAnalysis(SQLModel, table=True):
    __tablename__ = "audio_analysis"

    id: UUID = Field(default_factory=uuid4, primary_key=True)
    audio_id: UUID = Field(foreign_key="audio_files.id", unique=True, index=True)
    bpm: Optional[float] = None
    estimated_key: Optional[str] = None
    beat_timestamps: Optional[List[float]] = Field(default=None, sa_column=Column(JSON))
    downbeat_estimates: Optional[List[float]] = Field(default=None, sa_column=Column(JSON))
    energy_curve: Optional[List[Dict[str, Any]]] = Field(default=None, sa_column=Column(JSON))
    suggested_sections: Optional[List[Dict[str, Any]]] = Field(default=None, sa_column=Column(JSON))
    created_at: datetime = Field(default_factory=datetime.utcnow)

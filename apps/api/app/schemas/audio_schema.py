from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from uuid import UUID
from datetime import datetime


class AudioFileResponse(BaseModel):
    id: UUID
    project_id: UUID
    storage_url: str
    original_filename: Optional[str]
    duration_seconds: Optional[float]
    mime_type: Optional[str]
    analysis_status: str
    created_at: datetime

    class Config:
        from_attributes = True


class EnergyPoint(BaseModel):
    time: float
    energy: float


class SuggestedSection(BaseModel):
    label: str
    start: float
    end: float


class AudioAnalysisResponse(BaseModel):
    id: UUID
    audio_id: UUID
    bpm: Optional[float]
    estimated_key: Optional[str]
    beat_timestamps: Optional[List[float]]
    downbeat_estimates: Optional[List[float]]
    energy_curve: Optional[List[Dict[str, Any]]]
    suggested_sections: Optional[List[Dict[str, Any]]]
    created_at: datetime

    class Config:
        from_attributes = True

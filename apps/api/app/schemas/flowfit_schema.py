from pydantic import BaseModel
from typing import Optional, List
from uuid import UUID
from datetime import datetime


class FlowFitRequest(BaseModel):
    lyric_section_id: UUID
    flow_mode: str = "standard"  # slow, standard, double_time


class BarScore(BaseModel):
    bar_number: int
    score: float
    syllable_count: int
    density: str
    issue: Optional[str]
    suggestion: str


class FlowFitResponse(BaseModel):
    id: UUID
    project_id: UUID
    lyric_section_id: UUID
    overall_score: float
    bar_scores: List[dict]
    global_feedback: List[str]
    created_at: datetime

    class Config:
        from_attributes = True

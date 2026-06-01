from pydantic import BaseModel
from typing import Optional, List
from uuid import UUID
from datetime import datetime


class ProjectCreate(BaseModel):
    title: str
    genre: Optional[str] = None
    subgenre: Optional[str] = None
    mood: Optional[List[str]] = None
    bpm: Optional[float] = None
    musical_key: Optional[str] = None


class ProjectUpdate(BaseModel):
    title: Optional[str] = None
    genre: Optional[str] = None
    subgenre: Optional[str] = None
    mood: Optional[List[str]] = None
    bpm: Optional[float] = None
    musical_key: Optional[str] = None


class ProjectResponse(BaseModel):
    id: UUID
    user_id: UUID
    title: str
    genre: Optional[str]
    subgenre: Optional[str]
    mood: Optional[List[str]]
    bpm: Optional[float]
    musical_key: Optional[str]
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

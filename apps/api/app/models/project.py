from sqlmodel import SQLModel, Field, Column
from sqlalchemy import JSON
from typing import Optional, List
from uuid import uuid4, UUID
from datetime import datetime


class Project(SQLModel, table=True):
    __tablename__ = "projects"

    id: UUID = Field(default_factory=uuid4, primary_key=True)
    user_id: UUID = Field(foreign_key="users.id", index=True)
    title: str
    genre: Optional[str] = None
    subgenre: Optional[str] = None
    mood: Optional[List[str]] = Field(default=None, sa_column=Column(JSON))
    bpm: Optional[float] = None
    musical_key: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

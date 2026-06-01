from pydantic import BaseModel
from typing import Optional, List
from uuid import UUID
from datetime import datetime


class ExportRequest(BaseModel):
    format: str = "txt"  # txt, json


class ExportResponse(BaseModel):
    export_id: UUID
    project_id: UUID
    format: str
    content: str
    created_at: datetime

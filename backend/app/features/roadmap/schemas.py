from datetime import datetime
from uuid import UUID
from typing import Literal
from pydantic import BaseModel, ConfigDict


class RoadmapItemResponse(BaseModel):
    id: UUID
    skill: str
    title: str
    description: str | None
    priority: str
    estimated_days: int
    position: int
    status: str

    started_at: datetime | None
    completed_at: datetime | None

    model_config = ConfigDict(
        from_attributes=True,
    )


class RoadmapResponse(BaseModel):
    id: UUID
    workspace_id: UUID
    analysis_id: UUID

    title: str
    status: str

    progress_percentage: float

    items: list[RoadmapItemResponse]

    completed_at: datetime | None

    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(
        from_attributes=True,
    )

class RoadmapItemStatusUpdate(BaseModel):
    status: Literal[
        "not_started",
        "in_progress",
        "completed",
    ]
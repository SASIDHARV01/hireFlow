from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class WorkspaceOnboardingRequest(BaseModel):
    interested_field: str = Field(
        min_length=2,
        max_length=100,
    )

    experience_level: str = Field(
        min_length=2,
        max_length=50,
    )

    career_goal: str = Field(
        min_length=3,
        max_length=255,
    )

    dream_companies: list[str] = Field(
        default_factory=list,
        max_length=10,
    )

    daily_learning_minutes: int = Field(
        ge=15,
        le=720,
    )


class WorkspaceResponse(BaseModel):
    id: UUID
    user_id: UUID

    interested_field: str | None
    experience_level: str | None
    career_goal: str | None
    dream_companies: list[str] | None
    daily_learning_minutes: int | None
    onboarding_completed_at: datetime | None

    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(
        from_attributes=True,
    )
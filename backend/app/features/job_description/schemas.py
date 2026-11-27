from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, HttpUrl


class JobDescriptionTextRequest(BaseModel):
    role_title: str | None = Field(
        default=None,
        max_length=150,
    )

    company_name: str | None = Field(
        default=None,
        max_length=150,
    )

    job_description: str = Field(
        min_length=50,
        max_length=30000,
    )


class JobDescriptionURLRequest(BaseModel):
    url: HttpUrl

    role_title: str | None = Field(
        default=None,
        max_length=150,
    )

    company_name: str | None = Field(
        default=None,
        max_length=150,
    )


class JobDescriptionSummaryResponse(BaseModel):
    id: UUID
    role_title: str | None
    company_name: str | None
    source_type: str
    source_url: str | None
    created_at: datetime

    model_config = ConfigDict(
        from_attributes=True,
    )


class JobDescriptionResponse(BaseModel):
    id: UUID
    workspace_id: UUID

    role_title: str | None
    company_name: str | None

    source_type: str
    source_url: str | None

    original_filename: str | None
    content_type: str | None

    raw_text: str | None
    normalized_text: str | None

    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(
        from_attributes=True,
    )
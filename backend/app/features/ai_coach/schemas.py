from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class CareerCoachChatRequest(BaseModel):
    message: str = Field(
        min_length=2,
        max_length=5000,
    )

    session_id: UUID | None = None

    model_config = ConfigDict(
        str_strip_whitespace=True,
    )


class CareerCoachSource(BaseModel):
    document_id: str | None
    document_type: str | None
    score: float | None
    text: str | None


class CareerCoachChatResponse(BaseModel):
    session_id: UUID
    response: str
    sources: list[CareerCoachSource]


class ChatMessageResponse(BaseModel):
    id: UUID
    role: str
    content: str
    created_at: datetime

    model_config = ConfigDict(
        from_attributes=True,
    )

class ChatSessionSummaryResponse(BaseModel):
    id: UUID
    title: str | None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(
        from_attributes=True,
    )


class ChatSessionDetailResponse(BaseModel):
    id: UUID
    title: str | None
    created_at: datetime
    updated_at: datetime

    messages: list[ChatMessageResponse]

    model_config = ConfigDict(
        from_attributes=True,
    )

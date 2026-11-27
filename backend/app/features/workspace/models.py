from datetime import datetime
from uuid import UUID, uuid4

from sqlalchemy import DateTime, ForeignKey, Integer, String
from sqlalchemy.dialects.postgresql import ARRAY, UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.sql import func

from app.shared.database.base import Base

class Workspace(Base):
    __tablename__ = "workspaces"

    analyses = relationship(
        "Analysis",
        back_populates="workspace",
        cascade="all, delete-orphan",
    )

    id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        primary_key=True,
        default=uuid4,
    )

    user_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey(
            "users.id",
            ondelete="CASCADE",
        ),
        unique=True,
        nullable=False,
        index=True,
    )

    interested_field: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True,
    )

    experience_level: Mapped[str | None] = mapped_column(
        String(50),
        nullable=True,
    )

    career_goal: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True,
    )

    dream_companies: Mapped[list[str] | None] = mapped_column(
        ARRAY(String(100)),
        nullable=True,
    )

    daily_learning_minutes: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True,
    )

    onboarding_completed_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )

    user = relationship(
        "User",
        back_populates="workspace",
    )

    roadmaps = relationship(
    "Roadmap",
    back_populates="workspace",
    cascade="all, delete-orphan",
    )
    resumes = relationship(
    "Resume",
    back_populates="workspace",
    cascade="all, delete-orphan",
    )
    job_descriptions = relationship(
    "JobDescription",
    back_populates="workspace",
    cascade="all, delete-orphan",
    )
    chat_sessions = relationship(
    "ChatSession",
    cascade="all, delete-orphan",
    )
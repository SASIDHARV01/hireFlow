from datetime import datetime
from uuid import UUID

from pydantic import BaseModel


class DashboardLatestAnalysis(BaseModel):
    id: UUID
    match_score: float | None
    created_at: datetime


class DashboardSkillGap(BaseModel):
    skill: str
    priority: str
    requirement_level: str | None = None


class DashboardActiveRoadmap(BaseModel):
    id: UUID
    title: str
    status: str
    progress_percentage: float

class DashboardScoreTrendPoint(BaseModel):
    analysis_id: UUID
    match_score: float | None
    created_at: datetime


class DashboardRecentActivity(BaseModel):
    type: str
    title: str
    created_at: datetime


class DashboardSummaryResponse(BaseModel):
    full_name: str
    email: str

    interested_field: str | None
    experience_level: str | None
    career_goal: str | None
    daily_learning_minutes: int | None
    score_trend: list[DashboardScoreTrendPoint]
    recent_activity: list[DashboardRecentActivity]
    onboarding_completed: bool

    profile_completion_percentage: int
    missing_profile_fields: list[str]

    resume_count: int
    analysis_count: int
    roadmap_count: int

    latest_analysis: DashboardLatestAnalysis | None

    top_skill_gaps: list[DashboardSkillGap]

    active_roadmap: DashboardActiveRoadmap | None

    roadmap_progress: float
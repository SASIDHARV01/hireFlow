from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict


class AnalysisCreateRequest(BaseModel):
    job_description_id: UUID
    resume_id: UUID | None = None


class AnalysisResponse(BaseModel):
    id: UUID

    workspace_id: UUID
    resume_id: UUID
    job_description_id: UUID
    top_skill_gaps: list[SkillGapItem] | None
    status: str
    learning_plan: list[LearningPlanItem] | None
    match_score: float | None

    resume_skills: list[str] | None
    job_description_skills: list[str] | None
    matched_skills: list[str] | None
    missing_skills: list[str] | None

    strengths: str | None
    weaknesses: str | None

    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(
        from_attributes=True,
    )
    skill_match_score: float | None
    semantic_similarity_score: float | None
    skill_gaps: list[SkillGapItem] | None

class SkillGapItem(BaseModel):
    skill: str
    category: str
    priority: str
    requirement_level: str
    reason: str
    recommendation: str

class LearningPlanItem(BaseModel):
    order: int
    skill: str
    priority: str
    estimated_days: int
    goal: str
from datetime import datetime
from uuid import UUID
from pydantic import BaseModel, ConfigDict


class ResumeResponse(BaseModel):
    id: UUID
    workspace_id: UUID
    is_active: bool
    original_filename: str
    content_type: str
    file_size_bytes: int
    version: int

    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(
        from_attributes=True,
    )

class ResumeComparisonItem(BaseModel):
    type: str
    original: str
    improved: str
class StructuredResumeSection(BaseModel):
    name: str
    lines: list[str]

class ResumeComparisonResponse(BaseModel):
    original_resume_id: UUID
    improved_resume_id: UUID
    total_changes: int
    changes: list[ResumeComparisonItem]
    
class ResumeVersionGenerationRequest(BaseModel):
    job_description_id: UUID

class ResumeDetailResponse(ResumeResponse):
    extracted_text: str | None

class ResumeImprovementRequest(BaseModel):
    job_description_id: UUID


class ResumeBulletImprovement(BaseModel):
    bullet: str
    issues: list[str]
    needs_improvement: bool
    suggested_rewrite: str | None


class ResumeKeywordSuggestion(BaseModel):
    skill: str
    suggestion: str


class ResumeImprovementResponse(BaseModel):
    resume_id: UUID
    job_description_id: UUID

    total_bullets: int
    weak_bullet_count: int

    bullets: list[ResumeBulletImprovement]
    structured_resume: list[StructuredResumeSection]
    missing_jd_skills: list[str]
    keyword_suggestions: list[ResumeKeywordSuggestion]
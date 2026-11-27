from sqlalchemy.orm import Session
from uuid import UUID
from app.features.analysis.models import Analysis
from app.features.analysis.repository import create_analysis
from app.features.analysis.schemas import AnalysisCreateRequest
from app.features.auth.models import User
from app.features.job_description.repository import get_job_description_by_id
from app.features.analysis.matcher import compare_skills
from app.features.analysis.skill_extractor import extract_skills
from app.features.analysis.skill_gap import build_skill_gaps
from app.features.analysis.gap_ranker import (
    get_top_skill_gaps,
)
from app.features.ai_coach.tasks import (
    safe_index_analysis,
)
from app.features.analysis.learning_plan import (
    build_learning_plan,
)
from app.features.resume.repository import (
    get_active_resume,
    get_resume_by_id,
)
from app.features.analysis.scorer import (
    calculate_skill_match_score,
)

from app.features.analysis.semantic_scorer import (
    calculate_semantic_similarity,
)

from app.features.analysis.final_scorer import (
    calculate_final_match_score,
)
from app.features.analysis.explainer import (
    build_strengths,
    build_weaknesses,
)
from app.features.analysis.repository import (
    create_analysis,
    get_analyses_by_workspace_id,
    get_analysis_by_id,
)
from app.features.analysis.skill_gap import (
    build_skill_gaps,
)
from app.features.workspace.repository import (
    get_workspace_by_user_id,
)
class AnalysisNotFoundError(Exception):
    pass

class WorkspaceNotFoundError(Exception):
    pass


class ResumeNotFoundError(Exception):
    pass


class ActiveResumeNotFoundError(Exception):
    pass


class JobDescriptionNotFoundError(Exception):
    pass


def create_user_analysis(
    db: Session,
    *,
    current_user: User,
    data: AnalysisCreateRequest,
) -> Analysis:
    workspace = get_workspace_by_user_id(
        db,
        current_user.id,
    )

    if workspace is None:
        raise WorkspaceNotFoundError

    job_description = get_job_description_by_id(
        db,
        data.job_description_id,
    )

    if (
        job_description is None
        or job_description.workspace_id != workspace.id
    ):
        raise JobDescriptionNotFoundError

    if data.resume_id is not None:
        resume = get_resume_by_id(
            db,
            data.resume_id,
        )

        if (
            resume is None
            or resume.workspace_id != workspace.id
        ):
            raise ResumeNotFoundError

    else:
        resume = get_active_resume(
            db,
            workspace.id,
        )

        if resume is None:
            raise ActiveResumeNotFoundError

    analysis = create_analysis(
        db,
        workspace_id=workspace.id,
        resume_id=resume.id,
        job_description_id=job_description.id,
    )

    db.commit()
    db.refresh(analysis)

    try:
        return run_skill_analysis(
            db,
            analysis=analysis,
            resume_text=resume.extracted_text or "",
            job_description_text=(
                job_description.normalized_text or job_description.raw_text or ""
            ),
        )
    except Exception:
        db.rollback()
        analysis.status = "failed"
        db.add(analysis)
        db.commit()
        raise

def run_skill_analysis(
    db: Session,
    *,
    analysis: Analysis,
    resume_text: str,
    job_description_text: str,
) -> Analysis:
    analysis.status = "processing"

    resume_skills = extract_skills(
        resume_text
    )

    job_description_skills = extract_skills(
        job_description_text
    )

    matched_skills, missing_skills = compare_skills(
        resume_skills,
        job_description_skills,
    )
    skill_match_score = calculate_skill_match_score(
    matched_skills,
    job_description_skills,
    )
    semantic_similarity_score = calculate_semantic_similarity(
    resume_text,
    job_description_text,
    )
    match_score = calculate_final_match_score(
    skill_match_score,
    semantic_similarity_score,
    )
    strengths = build_strengths(
    matched_skills
    )
    weaknesses = build_weaknesses(
        missing_skills
    )
    skill_gaps = build_skill_gaps(
    missing_skills,
    job_description_text,
    )
    top_skill_gaps = get_top_skill_gaps(
    skill_gaps,
    limit=3,
    )
    learning_plan = build_learning_plan(
        top_skill_gaps,
    )
    analysis.resume_skills = resume_skills
    analysis.job_description_skills = job_description_skills
    analysis.matched_skills = matched_skills
    analysis.missing_skills = missing_skills
    analysis.skill_gaps = skill_gaps
    analysis.skill_match_score = skill_match_score
    analysis.semantic_similarity_score = semantic_similarity_score
    analysis.match_score = match_score
    analysis.strengths = strengths
    analysis.weaknesses = weaknesses
    analysis.top_skill_gaps = top_skill_gaps
    analysis.learning_plan = learning_plan

    analysis.status = "completed"
    db.add(analysis)
    db.commit()
    db.refresh(analysis)

    safe_index_analysis(
        analysis
    )

    return analysis

def list_user_analyses(
    db: Session,
    *,
    current_user: User,
) -> list[Analysis]:
    workspace = get_workspace_by_user_id(
        db,
        current_user.id,
    )

    if workspace is None:
        raise WorkspaceNotFoundError

    return get_analyses_by_workspace_id(
        db,
        workspace.id,
    )
def get_user_analysis(
    db: Session,
    *,
    current_user: User,
    analysis_id: UUID,
) -> Analysis:
    workspace = get_workspace_by_user_id(
        db,
        current_user.id,
    )

    if workspace is None:
        raise WorkspaceNotFoundError

    analysis = get_analysis_by_id(
        db,
        analysis_id,
    )

    if (
        analysis is None
        or analysis.workspace_id != workspace.id
    ):
        raise AnalysisNotFoundError

    return analysis
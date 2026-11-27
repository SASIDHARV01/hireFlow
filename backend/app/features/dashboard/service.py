from sqlalchemy.orm import Session

from app.features.analysis.repository import (
    get_analyses_by_workspace_id,
)
from app.features.auth.models import User
from app.features.dashboard.schemas import (
    DashboardActiveRoadmap,
    DashboardLatestAnalysis,
    DashboardRecentActivity,
    DashboardScoreTrendPoint,
    DashboardSkillGap,
    DashboardSummaryResponse,
)
from app.features.resume.repository import (
    get_resumes_by_workspace_id,
)
from app.features.roadmap.repository import (
    get_roadmaps_by_workspace_id,
)
from app.features.workspace.repository import (
    get_workspace_by_user_id,
)


def calculate_profile_completion(
    *,
    interested_field: str | None,
    experience_level: str | None,
    career_goal: str | None,
    daily_learning_minutes: int | None,
) -> tuple[int, list[str]]:
    fields = {
        "interested_field": interested_field,
        "experience_level": experience_level,
        "career_goal": career_goal,
        "daily_learning_minutes": daily_learning_minutes,
    }

    missing_fields = [
        field_name
        for field_name, value in fields.items()
        if value is None
    ]

    completed_fields = (
        len(fields)
        - len(missing_fields)
    )

    percentage = int(
        (
            completed_fields
            / len(fields)
        )
        * 100
    )

    return (
        percentage,
        missing_fields,
    )


def get_dashboard_summary(
    db: Session,
    *,
    current_user: User,
) -> DashboardSummaryResponse:
    workspace = get_workspace_by_user_id(
        db,
        current_user.id,
    )

    interested_field = (
        workspace.interested_field
        if workspace
        else None
    )

    experience_level = (
        workspace.experience_level
        if workspace
        else None
    )

    career_goal = (
        workspace.career_goal
        if workspace
        else None
    )

    daily_learning_minutes = (
        workspace.daily_learning_minutes
        if workspace
        else None
    )

    (
        profile_completion_percentage,
        missing_profile_fields,
    ) = calculate_profile_completion(
        interested_field=interested_field,
        experience_level=experience_level,
        career_goal=career_goal,
        daily_learning_minutes=daily_learning_minutes,
    )

    if workspace is None:
        return DashboardSummaryResponse(
            full_name=current_user.full_name,
            email=current_user.email,

            interested_field=None,
            experience_level=None,
            career_goal=None,
            daily_learning_minutes=None,

            onboarding_completed=False,

            profile_completion_percentage=(
                profile_completion_percentage
            ),
            missing_profile_fields=(
                missing_profile_fields
            ),

            resume_count=0,
            analysis_count=0,
            roadmap_count=0,

            latest_analysis=None,
            top_skill_gaps=[],
            active_roadmap=None,
            roadmap_progress=0.0,

            score_trend=[],
            recent_activity=[],
        )

    resumes = get_resumes_by_workspace_id(
        db,
        workspace.id,
    )

    analyses = get_analyses_by_workspace_id(
        db,
        workspace.id,
    )

    roadmaps = get_roadmaps_by_workspace_id(
        db,
        workspace.id,
    )

    latest_analysis = (
        analyses[0]
        if analyses
        else None
    )

    active_roadmap = next(
        (
            roadmap
            for roadmap in roadmaps
            if roadmap.status
            in {
                "active",
                "in_progress",
            }
        ),
        None,
    )

    top_skill_gaps: list[
        DashboardSkillGap
    ] = []

    if latest_analysis is not None:
        for gap in (
            latest_analysis.top_skill_gaps
            or []
        )[:3]:
            top_skill_gaps.append(
                DashboardSkillGap(
                    skill=gap.get(
                        "skill",
                        "unknown",
                    ),
                    priority=gap.get(
                        "priority",
                        "low",
                    ),
                    requirement_level=gap.get(
                        "requirement_level"
                    ),
                )
            )

    latest_analysis_response = None

    if latest_analysis is not None:
        latest_analysis_response = (
            DashboardLatestAnalysis(
                id=latest_analysis.id,
                match_score=(
                    latest_analysis.match_score
                ),
                created_at=(
                    latest_analysis.created_at
                ),
            )
        )

    active_roadmap_response = None

    if active_roadmap is not None:
        active_roadmap_response = (
            DashboardActiveRoadmap(
                id=active_roadmap.id,
                title=active_roadmap.title,
                status=active_roadmap.status,
                progress_percentage=(
                    active_roadmap.progress_percentage
                ),
            )
        )

    roadmap_progress = (
        active_roadmap.progress_percentage
        if active_roadmap is not None
        else 0.0
    )

    score_trend = [
        DashboardScoreTrendPoint(
            analysis_id=analysis.id,
            match_score=analysis.match_score,
            created_at=analysis.created_at,
        )
        for analysis in reversed(
            analyses[:5]
        )
    ]

    recent_activity_items: list[
        DashboardRecentActivity
    ] = []

    for resume in resumes[:3]:
        recent_activity_items.append(
            DashboardRecentActivity(
                type="resume",
                title="Resume uploaded",
                created_at=resume.created_at,
            )
        )

    for analysis in analyses[:3]:
        recent_activity_items.append(
            DashboardRecentActivity(
                type="analysis",
                title="Resume analysis completed",
                created_at=analysis.created_at,
            )
        )

    for roadmap in roadmaps[:3]:
        recent_activity_items.append(
            DashboardRecentActivity(
                type="roadmap",
                title="Career roadmap created",
                created_at=roadmap.created_at,
            )
        )

    recent_activity_items.sort(
        key=lambda item: item.created_at,
        reverse=True,
    )

    recent_activity = (
        recent_activity_items[:5]
    )

    return DashboardSummaryResponse(
        full_name=current_user.full_name,
        email=current_user.email,

        interested_field=interested_field,
        experience_level=experience_level,
        career_goal=career_goal,
        daily_learning_minutes=(
            daily_learning_minutes
        ),

        onboarding_completed=(
            workspace.onboarding_completed_at
            is not None
        ),

        profile_completion_percentage=(
            profile_completion_percentage
        ),

        missing_profile_fields=(
            missing_profile_fields
        ),

        resume_count=len(resumes),
        analysis_count=len(analyses),
        roadmap_count=len(roadmaps),

        latest_analysis=(
            latest_analysis_response
        ),

        top_skill_gaps=top_skill_gaps,

        active_roadmap=(
            active_roadmap_response
        ),

        roadmap_progress=(
            roadmap_progress
        ),

        score_trend=score_trend,
        recent_activity=recent_activity,
    )
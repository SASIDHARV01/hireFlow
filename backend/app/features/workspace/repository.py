from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.features.workspace.models import Workspace


def create_workspace(
    db: Session,
    *,
    user_id: UUID,
) -> Workspace:
    workspace = Workspace(
        user_id=user_id,
    )

    db.add(workspace)
    db.flush()

    return workspace


def get_workspace_by_user_id(
    db: Session,
    user_id: UUID,
) -> Workspace | None:
    statement = select(Workspace).where(
        Workspace.user_id == user_id,
    )

    return db.scalar(statement)


def update_workspace_onboarding(
    db: Session,
    workspace: Workspace,
    *,
    interested_field: str,
    experience_level: str,
    career_goal: str,
    dream_companies: list[str],
    daily_learning_minutes: int,
) -> Workspace:
    workspace.interested_field = interested_field
    workspace.experience_level = experience_level
    workspace.career_goal = career_goal
    workspace.dream_companies = dream_companies
    workspace.daily_learning_minutes = daily_learning_minutes

    db.add(workspace)
    db.flush()

    return workspace
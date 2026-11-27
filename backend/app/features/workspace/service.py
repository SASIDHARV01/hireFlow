from datetime import UTC, datetime

from sqlalchemy.orm import Session
from pydantic import computed_field
from app.features.auth.models import User
from app.features.workspace.models import Workspace
from app.features.workspace.repository import (
    get_workspace_by_user_id,
    update_workspace_onboarding,
)
from app.features.workspace.schemas import WorkspaceOnboardingRequest


class WorkspaceNotFoundError(Exception):
    pass


def complete_onboarding(
    db: Session,
    *,
    current_user: User,
    data: WorkspaceOnboardingRequest,
) -> Workspace:
    workspace = get_workspace_by_user_id(
        db,
        current_user.id,
    )

    if workspace is None:
        raise WorkspaceNotFoundError

    workspace = update_workspace_onboarding(
        db,
        workspace,
        interested_field=data.interested_field.strip(),
        experience_level=data.experience_level.strip(),
        career_goal=data.career_goal.strip(),
        dream_companies=[
            company.strip()
            for company in data.dream_companies
        ],
        daily_learning_minutes=data.daily_learning_minutes,
    )

    if is_onboarding_complete(workspace):
        workspace.onboarding_completed_at = datetime.now(UTC)
    else:
        workspace.onboarding_completed_at = None

    db.commit()
    db.refresh(workspace)

    return workspace

def get_current_workspace(
    db: Session,
    *,
    current_user: User,
) -> Workspace:
    workspace = get_workspace_by_user_id(
        db,
        current_user.id,
    )

    if workspace is None:
        raise WorkspaceNotFoundError

    return workspace

def is_onboarding_complete(
    workspace: Workspace,
) -> bool:
    return all(
        [
            workspace.interested_field,
            workspace.experience_level,
            workspace.career_goal,
            workspace.daily_learning_minutes,
        ]
    )

@computed_field
@property
def onboarding_completed(self) -> bool:
    return self.onboarding_completed_at is not None
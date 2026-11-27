from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.features.workspace.service import (
    WorkspaceNotFoundError,
    complete_onboarding,
    get_current_workspace,
)
from app.db.database import get_db
from app.features.auth.dependencies import get_current_user
from app.features.auth.models import User
from .schemas import (
    WorkspaceOnboardingRequest,
    WorkspaceResponse,
)
from app.features.workspace.service import (
    WorkspaceNotFoundError,
    complete_onboarding,
)


router = APIRouter(
    prefix="/api/v1/workspace",
    tags=["Workspace"],
)


@router.patch(
    "/onboarding",
    response_model=WorkspaceResponse,
)
def update_onboarding(
    data: WorkspaceOnboardingRequest,
    current_user: Annotated[
        User,
        Depends(get_current_user),
    ],
    db: Annotated[
        Session,
        Depends(get_db),
    ],
) -> WorkspaceResponse:
    try:
        workspace = complete_onboarding(
            db,
            current_user=current_user,
            data=data,
        )

    except WorkspaceNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Workspace not found.",
        )

    return WorkspaceResponse.model_validate(
        workspace
    )

@router.get(
    "",
    response_model=WorkspaceResponse,
)
def get_workspace(
    current_user: Annotated[
        User,
        Depends(get_current_user),
    ],
    db: Annotated[
        Session,
        Depends(get_db),
    ],
) -> WorkspaceResponse:
    try:
        workspace = get_current_workspace(
            db,
            current_user=current_user,
        )

    except WorkspaceNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Workspace not found.",
        )

    return WorkspaceResponse.model_validate(
        workspace
    )
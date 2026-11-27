from typing import Annotated
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.features.analysis.schemas import (
    AnalysisCreateRequest,
    AnalysisResponse,
)
from app.features.analysis.service import (
    ActiveResumeNotFoundError,
    AnalysisNotFoundError,
    JobDescriptionNotFoundError,
    ResumeNotFoundError,
    WorkspaceNotFoundError,
    create_user_analysis,
    get_user_analysis,
    list_user_analyses,
)
from app.features.auth.dependencies import get_current_user
from app.features.auth.models import User


router = APIRouter(
    prefix="/api/v1/analyses",
    tags=["Analyses"],
)


@router.post(
    "",
    response_model=AnalysisResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_analysis_endpoint(
    data: AnalysisCreateRequest,
    current_user: Annotated[
        User,
        Depends(get_current_user),
    ],
    db: Annotated[
        Session,
        Depends(get_db),
    ],
) -> AnalysisResponse:
    try:
        analysis = create_user_analysis(
            db,
            current_user=current_user,
            data=data,
        )

    except WorkspaceNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Workspace not found.",
        )

    except JobDescriptionNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Job Description not found.",
        )

    except ResumeNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Resume not found.",
        )

    except ActiveResumeNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No active resume found.",
        )

    return AnalysisResponse.model_validate(
        analysis
    )

@router.get(
    "",
    response_model=list[AnalysisResponse],
)
def list_analyses(
    current_user: Annotated[
        User,
        Depends(get_current_user),
    ],
    db: Annotated[
        Session,
        Depends(get_db),
    ],
) -> list[AnalysisResponse]:
    try:
        analyses = list_user_analyses(
            db,
            current_user=current_user,
        )

    except WorkspaceNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Workspace not found.",
        )

    return [
        AnalysisResponse.model_validate(
            analysis
        )
        for analysis in analyses
    ]
@router.get(
    "/{analysis_id}",
    response_model=AnalysisResponse,
)
def get_analysis(
    analysis_id: UUID,
    current_user: Annotated[
        User,
        Depends(get_current_user),
    ],
    db: Annotated[
        Session,
        Depends(get_db),
    ],
) -> AnalysisResponse:
    try:
        analysis = get_user_analysis(
            db,
            current_user=current_user,
            analysis_id=analysis_id,
        )

    except WorkspaceNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Workspace not found.",
        )

    except AnalysisNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Analysis not found.",
        )

    return AnalysisResponse.model_validate(
        analysis
    )
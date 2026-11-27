from typing import Annotated
from fastapi import (
    APIRouter,
    Depends,
    File,
    HTTPException,
    UploadFile,
    status,
)
from sqlalchemy.orm import Session
from app.features.resume.extractor import ResumeExtractionError
from app.db.database import get_db
from app.features.auth.dependencies import get_current_user
from app.features.auth.models import User

from uuid import UUID

from app.features.resume.schemas import (
    ResumeDetailResponse,
    ResumeResponse,
    ResumeImprovementRequest,
    ResumeImprovementResponse,
    ResumeVersionGenerationRequest,
    ResumeComparisonResponse,
)

from app.features.resume.service import (
    ResumeNotFoundError,
    ResumeValidationError,
    WorkspaceNotFoundError,
    remove_user_resume,
    get_user_resume,
    list_user_resumes,
    set_active_resume,
    upload_resume,
    JobDescriptionTextMissingError,
    ResumeImprovementJobDescriptionNotFoundError,
    ResumeTextMissingError,
    improve_user_resume,
    generate_improved_resume_version,
    compare_resume_versions,
)


router = APIRouter(
    prefix="/api/v1/resumes",
    tags=["Resumes"],
)


@router.post(
    "",
    response_model=ResumeResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_resume_upload(
    file: Annotated[
        UploadFile,
        File(...),
    ],
    current_user: Annotated[
        User,
        Depends(get_current_user),
    ],
    db: Annotated[
        Session,
        Depends(get_db),
    ],
) -> ResumeResponse:
    try:
        resume = await upload_resume(
            db,
            current_user=current_user,
            file=file,
        )

    except ResumeValidationError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        )

    except WorkspaceNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Workspace not found.",
        )
    except ResumeExtractionError as exc:
        raise HTTPException(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        detail=str(exc),
    )
    return ResumeResponse.model_validate(
        resume
    )
@router.get(
    "",
    response_model=list[ResumeResponse],
)
def list_resumes(
    current_user: Annotated[
        User,
        Depends(get_current_user),
    ],
    db: Annotated[
        Session,
        Depends(get_db),
    ],
) -> list[ResumeResponse]:
    try:
        resumes = list_user_resumes(
            db,
            current_user=current_user,
        )

    except WorkspaceNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Workspace not found.",
        )

    return [
        ResumeResponse.model_validate(resume)
        for resume in resumes
    ]

@router.get(
    "/{resume_id}",
    response_model=ResumeDetailResponse,
)
def get_resume(
    resume_id: UUID,
    current_user: Annotated[
        User,
        Depends(get_current_user),
    ],
    db: Annotated[
        Session,
        Depends(get_db),
    ],
) -> ResumeDetailResponse:
    try:
        resume = get_user_resume(
            db,
            current_user=current_user,
            resume_id=resume_id,
        )

    except WorkspaceNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Workspace not found.",
        )

    except ResumeNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Resume not found.",
        )

    return ResumeDetailResponse.model_validate(
        resume
    )

@router.delete(
    "/{resume_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def remove_resume(
    resume_id: UUID,
    current_user: Annotated[
        User,
        Depends(get_current_user),
    ],
    db: Annotated[
        Session,
        Depends(get_db),
    ],
) -> None:
    try:
        remove_user_resume(
            db,
            current_user=current_user,
            resume_id=resume_id,
        )

    except WorkspaceNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Workspace not found.",
        )

    except ResumeNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Resume not found.",
        )

@router.patch(
    "/{resume_id}/active",
    response_model=ResumeResponse,
)
def activate_resume(
    resume_id: UUID,
    current_user: Annotated[
        User,
        Depends(get_current_user),
    ],
    db: Annotated[
        Session,
        Depends(get_db),
    ],
) -> ResumeResponse:
    try:
        resume = set_active_resume(
            db,
            current_user=current_user,
            resume_id=resume_id,
        )

    except WorkspaceNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Workspace not found.",
        )

    except ResumeNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Resume not found.",
        )

    return ResumeResponse.model_validate(
        resume
    )

@router.post(
    "/{resume_id}/improve",
    response_model=ResumeImprovementResponse,
)
def improve_resume(
    resume_id: UUID,
    payload: ResumeImprovementRequest,
    current_user: Annotated[
        User,
        Depends(get_current_user),
    ],
    db: Annotated[
        Session,
        Depends(get_db),
    ],
) -> ResumeImprovementResponse:
    try:
        result = improve_user_resume(
            db,
            current_user=current_user,
            resume_id=resume_id,
            job_description_id=payload.job_description_id,
        )

    except WorkspaceNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Workspace not found.",
        )

    except ResumeNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Resume not found.",
        )

    except ResumeImprovementJobDescriptionNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Job description not found.",
        )

    except ResumeTextMissingError:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Resume does not contain extracted text.",
        )

    except JobDescriptionTextMissingError:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Job description does not contain usable text.",
        )

    return ResumeImprovementResponse.model_validate(
        result
    )

@router.post(
    "/{resume_id}/generate-improved-version",
    response_model=ResumeResponse,
    status_code=status.HTTP_201_CREATED,
)
def generate_improved_version(
    resume_id: UUID,
    payload: ResumeVersionGenerationRequest,
    current_user: Annotated[
        User,
        Depends(get_current_user),
    ],
    db: Annotated[
        Session,
        Depends(get_db),
    ],
) -> ResumeResponse:
    try:
        resume = generate_improved_resume_version(
            db,
            current_user=current_user,
            resume_id=resume_id,
            job_description_id=payload.job_description_id,
        )

    except WorkspaceNotFoundError:
        raise HTTPException(
            status_code=404,
            detail="Workspace not found.",
        )

    except ResumeNotFoundError:
        raise HTTPException(
            status_code=404,
            detail="Resume not found.",
        )

    except ResumeImprovementJobDescriptionNotFoundError:
        raise HTTPException(
            status_code=404,
            detail="Job description not found.",
        )

    except ResumeTextMissingError:
        raise HTTPException(
            status_code=422,
            detail="Resume does not contain extracted text.",
        )

    except JobDescriptionTextMissingError:
        raise HTTPException(
            status_code=422,
            detail="Job description does not contain usable text.",
        )

    return ResumeResponse.model_validate(
        resume
    )

@router.get(
    "/{original_resume_id}/compare/{improved_resume_id}",
    response_model=ResumeComparisonResponse,
)
def compare_resumes(
    original_resume_id: UUID,
    improved_resume_id: UUID,
    current_user: Annotated[
        User,
        Depends(get_current_user),
    ],
    db: Annotated[
        Session,
        Depends(get_db),
    ],
) -> ResumeComparisonResponse:
    try:
        result = compare_resume_versions(
            db,
            current_user=current_user,
            original_resume_id=original_resume_id,
            improved_resume_id=improved_resume_id,
        )

    except WorkspaceNotFoundError:
        raise HTTPException(
            status_code=404,
            detail="Workspace not found.",
        )

    except ResumeNotFoundError:
        raise HTTPException(
            status_code=404,
            detail="Resume not found.",
        )

    except ResumeTextMissingError:
        raise HTTPException(
            status_code=422,
            detail="Resume does not contain extracted text.",
        )

    return ResumeComparisonResponse.model_validate(
        result
    )
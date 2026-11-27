from typing import Annotated
from uuid import UUID
from fastapi import (
    APIRouter,
    Depends,
    File,
    Form,
    HTTPException,
    UploadFile,
    status,
)
from sqlalchemy.orm import Session
from pydantic import BaseModel, Field, HttpUrl
from app.db.database import get_db
from app.features.auth.dependencies import get_current_user
from app.features.auth.models import User
from app.features.job_description.schemas import (
    JobDescriptionResponse,
    JobDescriptionSummaryResponse,
    JobDescriptionTextRequest,
    JobDescriptionURLRequest,
)
from app.features.job_description.url_fetcher import (
    JobDescriptionURLFetchError,
)
from app.features.job_description.extractor import (
    JobDescriptionExtractionError,
)
from app.features.job_description.service import (
    JobDescriptionNotFoundError,
    JobDescriptionValidationError,
    WorkspaceNotFoundError,
    create_job_description_from_pdf,
    create_job_description_from_text,
    create_job_description_from_image,
    create_job_description_from_url,
    list_user_job_descriptions,
    get_user_job_description,
    remove_user_job_description,
)


router = APIRouter(
    prefix="/api/v1/job-descriptions",
    tags=["Job Descriptions"],
)


@router.post(
    "/text",
    response_model=JobDescriptionResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_text_job_description(
    data: JobDescriptionTextRequest,
    current_user: Annotated[
        User,
        Depends(get_current_user),
    ],
    db: Annotated[
        Session,
        Depends(get_db),
    ],
) -> JobDescriptionResponse:
    try:
        job_description = create_job_description_from_text(
            db,
            current_user=current_user,
            data=data,
        )

    except WorkspaceNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Workspace not found.",
        )

    return JobDescriptionResponse.model_validate(
        job_description
    )

@router.post(
    "/pdf",
    response_model=JobDescriptionResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_pdf_job_description_endpoint(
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
    role_title: Annotated[
        str | None,
        Form(),
    ] = None,
    company_name: Annotated[
        str | None,
        Form(),
    ] = None,
) -> JobDescriptionResponse:
    try:
        job_description = await create_job_description_from_pdf(
            db,
            current_user=current_user,
            file=file,
            role_title=role_title,
            company_name=company_name,
        )

    except WorkspaceNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Workspace not found.",
        )

    except JobDescriptionValidationError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        )

    except JobDescriptionExtractionError as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(exc),
        )

    return JobDescriptionResponse.model_validate(
        job_description
    )

@router.post(
    "/image",
    response_model=JobDescriptionResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_image_job_description_endpoint(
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
    role_title: Annotated[
        str | None,
        Form(),
    ] = None,
    company_name: Annotated[
        str | None,
        Form(),
    ] = None,
) -> JobDescriptionResponse:
    try:
        job_description = await create_job_description_from_image(
            db,
            current_user=current_user,
            file=file,
            role_title=role_title,
            company_name=company_name,
        )

    except WorkspaceNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Workspace not found.",
        )

    except JobDescriptionValidationError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        )

    except JobDescriptionExtractionError as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(exc),
        )

    return JobDescriptionResponse.model_validate(
        job_description
    )

@router.post(
    "/url",
    response_model=JobDescriptionResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_url_job_description_endpoint(
    data: JobDescriptionURLRequest,
    current_user: Annotated[
        User,
        Depends(get_current_user),
    ],
    db: Annotated[
        Session,
        Depends(get_db),
    ],
) -> JobDescriptionResponse:
    try:
        job_description = await create_job_description_from_url(
            db,
            current_user=current_user,
            data=data,
        )

    except WorkspaceNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Workspace not found.",
        )

    except JobDescriptionURLFetchError as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(exc),
        )

    return JobDescriptionResponse.model_validate(
        job_description
    )
@router.get(
    "",
    response_model=list[JobDescriptionSummaryResponse],
)
def list_job_descriptions(
    current_user: Annotated[
        User,
        Depends(get_current_user),
    ],
    db: Annotated[
        Session,
        Depends(get_db),
    ],
) -> list[JobDescriptionSummaryResponse]:
    job_descriptions = list_user_job_descriptions(
        db,
        current_user=current_user,
    )

    return [
        JobDescriptionSummaryResponse.model_validate(
            job_description
        )
        for job_description in job_descriptions
    ]

@router.get(
    "/{job_description_id}",
    response_model=JobDescriptionResponse,
)
def get_job_description(
    job_description_id: UUID,
    current_user: Annotated[
        User,
        Depends(get_current_user),
    ],
    db: Annotated[
        Session,
        Depends(get_db),
    ],
) -> JobDescriptionResponse:
    try:
        job_description = get_user_job_description(
            db,
            current_user=current_user,
            job_description_id=job_description_id,
        )

    except JobDescriptionNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Job Description not found.",
        )

    return JobDescriptionResponse.model_validate(
        job_description
    )
@router.delete(
    "/{job_description_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def remove_job_description(
    job_description_id: UUID,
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
        remove_user_job_description(
            db,
            current_user=current_user,
            job_description_id=job_description_id,
        )

    except JobDescriptionNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Job Description not found.",
        )
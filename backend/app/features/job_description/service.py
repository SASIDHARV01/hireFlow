from sqlalchemy.orm import Session
from app.features.job_description.normalizer import (
    normalize_job_description_text,
)
from app.features.ai_coach.tasks import (
    safe_index_job_description,
)
from app.features.ai_coach.tasks import (
    safe_delete_document_vectors,
)
from app.features.auth.models import User
from app.features.job_description.models import JobDescription
from app.features.job_description.repository import (
    create_image_job_description,
    create_pdf_job_description,
    create_text_job_description,
    create_url_job_description,
    get_job_descriptions_by_workspace_id,
    delete_job_description,
    get_job_description_by_id,
)
from app.features.job_description.schemas import (
    JobDescriptionTextRequest,
    JobDescriptionURLRequest,
)
from app.features.job_description.url_fetcher import (
    extract_job_page_text,
    fetch_html,
)

from app.features.workspace.repository import (
    get_workspace_by_user_id,
)
from pathlib import Path
from datetime import datetime
from uuid import uuid4
from uuid import UUID
from fastapi import UploadFile

from app.features.job_description.extractor import (
    JobDescriptionExtractionError,
    extract_image_text,
    extract_pdf_text,
)
from app.features.job_description.repository import (
    create_image_job_description,
    create_pdf_job_description,
    create_text_job_description,
)


ALLOWED_IMAGE_EXTENSIONS = {
    ".jpg",
    ".jpeg",
    ".png",
    ".webp",
}

ALLOWED_IMAGE_CONTENT_TYPES = {
    "image/jpeg",
    "image/png",
    "image/webp",
}
MAX_JD_FILE_SIZE = 5 * 1024 * 1024

class WorkspaceNotFoundError(Exception):
    pass


def create_job_description_from_text(
    db: Session,
    *,
    current_user: User,
    data: JobDescriptionTextRequest,
) -> JobDescription:
    workspace = get_workspace_by_user_id(
        db,
        current_user.id,
    )

    if workspace is None:
        raise WorkspaceNotFoundError

    job_description = create_text_job_description(
        db,
        workspace_id=workspace.id,
        role_title=(
            data.role_title.strip()
            if data.role_title
            else None
        ),
        company_name=(
            data.company_name.strip()
            if data.company_name
            else None
        ),
        raw_text=data.job_description.strip(),
    )

    db.commit()
    db.refresh(job_description)

    return job_description

MAX_JD_FILE_SIZE = 5 * 1024 * 1024

JD_UPLOAD_ROOT = Path(
    "storage/job_descriptions"
)


class JobDescriptionValidationError(Exception):
    pass

async def create_job_description_from_pdf(
    db: Session,
    *,
    current_user: User,
    file: UploadFile,
    role_title: str | None = None,
    company_name: str | None = None,
) -> JobDescription:
    workspace = get_workspace_by_user_id(
        db,
        current_user.id,
    )

    if workspace is None:
        raise WorkspaceNotFoundError

    if not file.filename:
        raise JobDescriptionValidationError(
            "Job Description filename is missing."
        )

    extension = Path(
        file.filename
    ).suffix.lower()

    if extension != ".pdf":
        raise JobDescriptionValidationError(
            "Only PDF files are supported for this endpoint."
        )

    if file.content_type != "application/pdf":
        raise JobDescriptionValidationError(
            "Invalid PDF content type."
        )

    workspace_directory = (
        JD_UPLOAD_ROOT / str(workspace.id)
    )

    workspace_directory.mkdir(
        parents=True,
        exist_ok=True,
    )

    stored_filename = (
        f"{uuid4().hex}.pdf"
    )

    destination = (
        workspace_directory / stored_filename
    )

    file_size = 0

    try:
        with destination.open("wb") as output_file:
            while chunk := await file.read(
                1024 * 1024
            ):
                file_size += len(chunk)

                if file_size > MAX_JD_FILE_SIZE:
                    raise JobDescriptionValidationError(
                        "Job Description PDF must be 5 MB or smaller."
                    )

                output_file.write(chunk)

        extracted_text = extract_pdf_text(
            destination
        )

        job_description = create_pdf_job_description(
            db,
            workspace_id=workspace.id,
            role_title=(
                role_title.strip()
                if role_title
                else None
            ),
            company_name=(
                company_name.strip()
                if company_name
                else None
            ),
            original_filename=file.filename,
            stored_filename=stored_filename,
            file_path=str(destination),
            content_type=file.content_type,
            raw_text=extracted_text,
        )

        db.commit()
        db.refresh(job_description)

        return job_description

    except Exception:
        db.rollback()

        if destination.exists():
            destination.unlink()

        raise

    finally:
        await file.close()

async def create_job_description_from_image(
    db: Session,
    *,
    current_user: User,
    file: UploadFile,
    role_title: str | None = None,
    company_name: str | None = None,
) -> JobDescription:
    workspace = get_workspace_by_user_id(
        db,
        current_user.id,
    )

    if workspace is None:
        raise WorkspaceNotFoundError

    if not file.filename:
        raise JobDescriptionValidationError(
            "Job Description image filename is missing."
        )

    extension = Path(
        file.filename
    ).suffix.lower()

    if extension not in ALLOWED_IMAGE_EXTENSIONS:
        raise JobDescriptionValidationError(
            "Only JPG, JPEG, PNG, and WEBP images are supported."
        )

    if file.content_type not in ALLOWED_IMAGE_CONTENT_TYPES:
        raise JobDescriptionValidationError(
            "Invalid image content type."
        )

    workspace_directory = (
        JD_UPLOAD_ROOT / str(workspace.id)
    )

    workspace_directory.mkdir(
        parents=True,
        exist_ok=True,
    )

    stored_filename = (
        f"{uuid4().hex}{extension}"
    )

    destination = (
        workspace_directory / stored_filename
    )

    file_size = 0

    try:
        with destination.open("wb") as output_file:
            while chunk := await file.read(
                1024 * 1024
            ):
                file_size += len(chunk)

                if file_size > MAX_JD_FILE_SIZE:
                    raise JobDescriptionValidationError(
                        "Job Description image must be 5 MB or smaller."
                    )

                output_file.write(chunk)

        extracted_text = extract_image_text(
            destination
        )

        job_description = create_image_job_description(
            db,
            workspace_id=workspace.id,
            role_title=(
                role_title.strip()
                if role_title
                else None
            ),
            company_name=(
                company_name.strip()
                if company_name
                else None
            ),
            original_filename=file.filename,
            stored_filename=stored_filename,
            file_path=str(destination),
            content_type=file.content_type,
            raw_text=extracted_text,
        )

        db.commit()
        db.refresh(job_description)

        return job_description

    except Exception:
        db.rollback()

        if destination.exists():
            destination.unlink()

        raise

    finally:
        await file.close()

async def create_job_description_from_url(
    db: Session,
    *,
    current_user: User,
    data: JobDescriptionURLRequest,
) -> JobDescription:
    workspace = get_workspace_by_user_id(
        db,
        current_user.id,
    )

    if workspace is None:
        raise WorkspaceNotFoundError

    source_url = str(
        data.url
    )

    html = await fetch_html(
        source_url
    )

    extracted_text = extract_job_page_text(
        html
    )

    try:
        job_description = create_url_job_description(
            db,
            workspace_id=workspace.id,
            role_title=(
                data.role_title.strip()
                if data.role_title
                else None
            ),
            company_name=(
                data.company_name.strip()
                if data.company_name
                else None
            ),
            source_url=source_url,
            raw_text=extracted_text,
        )

        db.commit()
        db.refresh(
            job_description
        )

        return job_description

    except Exception:
        db.rollback()
        raise

    raw_text = data.job_description.strip()

    job_description = create_text_job_description(
        db,
        workspace_id=workspace.id,
        role_title=(
            data.role_title.strip()
            if data.role_title
            else None
        ),
        company_name=(
            data.company_name.strip()
            if data.company_name
            else None
        ),
        raw_text=raw_text,
    )

    job_description.normalized_text = (
        normalize_job_description_text(
            raw_text
        )
    )

class JobDescriptionNotFoundError(Exception):
    pass


    def list_user_job_descriptions(
        db: Session,
        *,
        current_user: User,
    ) -> list[JobDescription]:
        workspace = get_workspace_by_user_id(
            db,
            current_user.id,
        )

        if workspace is None:
            raise WorkspaceNotFoundError

        return get_job_descriptions_by_workspace_id(
            db,
            workspace.id,
        )

class JobDescriptionNotFoundError(Exception):
    pass


def list_user_job_descriptions(
    db: Session,
    *,
    current_user: User,
) -> list[JobDescription]:
    workspace = get_workspace_by_user_id(
        db,
        current_user.id,
    )

    if workspace is None:
        raise WorkspaceNotFoundError

    return get_job_descriptions_by_workspace_id(
        db,
        workspace.id,
    )

def get_user_job_description(
    db: Session,
    *,
    current_user: User,
    job_description_id: UUID,
) -> JobDescription:
    workspace = get_workspace_by_user_id(
        db,
        current_user.id,
    )

    if workspace is None:
        raise WorkspaceNotFoundError

    job_description = get_job_description_by_id(
        db,
        job_description_id,
    )

    if (
        job_description is None
        or job_description.workspace_id
        != workspace.id
    ):
        raise JobDescriptionNotFoundError

    return job_description

def remove_user_job_description(
    db: Session,
    *,
    current_user: User,
    job_description_id: UUID,
) -> None:
    job_description = get_user_job_description(
        db,
        current_user=current_user,
        job_description_id=job_description_id,
    )

    deleted_job_description_id = job_description.id
    deleted_workspace_id = job_description.workspace_id

    file_path = (
        Path(job_description.file_path)
        if job_description.file_path
        else None
    )

    delete_job_description(
        db,
        job_description,
    )

    db.commit()

    safe_delete_document_vectors(
        workspace_id=deleted_workspace_id,
        document_id=deleted_job_description_id,
        document_type="job_description",
    )

    if (
        file_path is not None
        and file_path.exists()
    ):
        file_path.unlink()

from pydantic import BaseModel, ConfigDict

class JobDescriptionSummaryResponse(BaseModel):
    id: UUID
    role_title: str | None
    company_name: str | None
    source_type: str
    source_url: str | None
    created_at: datetime

    model_config = ConfigDict(
        from_attributes=True,
    )

class JobDescriptionSummaryResponse(BaseModel):
    id: UUID
    role_title: str | None
    company_name: str | None
    source_type: str
    source_url: str | None
    created_at: datetime

    model_config = ConfigDict(
        from_attributes=True,
    )
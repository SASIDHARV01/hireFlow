from uuid import UUID
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.features.job_description.models import JobDescription


def create_text_job_description(
    db: Session,
    *,
    workspace_id: UUID,
    role_title: str | None,
    company_name: str | None,
    raw_text: str,
) -> JobDescription:
    job_description = JobDescription(
        workspace_id=workspace_id,
        role_title=role_title,
        company_name=company_name,
        source_type="text",
        raw_text=raw_text,
    )

    db.add(job_description)
    db.flush()

    return job_description

def create_pdf_job_description(
    db: Session,
    *,
    workspace_id: UUID,
    role_title: str | None,
    company_name: str | None,
    original_filename: str,
    stored_filename: str,
    file_path: str,
    content_type: str,
    raw_text: str,
) -> JobDescription:
    job_description = JobDescription(
        workspace_id=workspace_id,
        role_title=role_title,
        company_name=company_name,
        source_type="pdf",
        original_filename=original_filename,
        stored_filename=stored_filename,
        file_path=file_path,
        content_type=content_type,
        raw_text=raw_text,
    )

    db.add(job_description)
    db.flush()

    return job_description

def create_image_job_description(
    db: Session,
    *,
    workspace_id: UUID,
    role_title: str | None,
    company_name: str | None,
    original_filename: str,
    stored_filename: str,
    file_path: str,
    content_type: str,
    raw_text: str,
) -> JobDescription:
    job_description = JobDescription(
        workspace_id=workspace_id,
        role_title=role_title,
        company_name=company_name,
        source_type="image",
        original_filename=original_filename,
        stored_filename=stored_filename,
        file_path=file_path,
        content_type=content_type,
        raw_text=raw_text,
    )

    db.add(job_description)
    db.flush()

    return job_description

def create_url_job_description(
    db: Session,
    *,
    workspace_id: UUID,
    role_title: str | None,
    company_name: str | None,
    source_url: str,
    raw_text: str,
) -> JobDescription:
    job_description = JobDescription(
        workspace_id=workspace_id,
        role_title=role_title,
        company_name=company_name,
        source_type="url",
        source_url=source_url,
        raw_text=raw_text,
    )

    db.add(job_description)
    db.flush()

    return job_description

def get_job_descriptions_by_workspace_id(
    db: Session,
    workspace_id: UUID,
) -> list[JobDescription]:
    statement = (
        select(JobDescription)
        .where(
            JobDescription.workspace_id == workspace_id,
        )
        .order_by(
            JobDescription.created_at.desc(),
        )
    )

    return list(
        db.scalars(statement).all()
    )


def get_job_description_by_id(
    db: Session,
    job_description_id: UUID,
) -> JobDescription | None:
    return db.get(
        JobDescription,
        job_description_id,
    )


def update_normalized_text(
    db: Session,
    job_description: JobDescription,
    *,
    normalized_text: str,
) -> JobDescription:
    job_description.normalized_text = normalized_text

    db.add(job_description)
    db.flush()

    return job_description


def delete_job_description(
    db: Session,
    job_description: JobDescription,
) -> None:
    db.delete(job_description)
    db.flush()
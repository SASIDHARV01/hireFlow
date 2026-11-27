from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.features.resume.models import Resume


def get_next_resume_version(
    db: Session,
    workspace_id: UUID,
) -> int:
    statement = select(
        func.max(Resume.version)
    ).where(
        Resume.workspace_id == workspace_id,
    )

    current_version = db.scalar(statement)

    if current_version is None:
        return 1

    return current_version + 1


def create_resume(
    db: Session,
    *,
    workspace_id: UUID,
    original_filename: str,
    stored_filename: str,
    file_path: str,
    content_type: str,
    file_size_bytes: int,
    version: int,
) -> Resume:
    resume = Resume(
        workspace_id=workspace_id,
        original_filename=original_filename,
        stored_filename=stored_filename,
        file_path=file_path,
        content_type=content_type,
        file_size_bytes=file_size_bytes,
        version=version,
    )

    db.add(resume)
    db.flush()

    return resume


def update_extracted_text(
    db: Session,
    resume: Resume,
    *,
    extracted_text: str,
) -> Resume:
    resume.extracted_text = extracted_text

    db.add(resume)
    db.flush()

    return resume


def get_resumes_by_workspace_id(
    db: Session,
    workspace_id: UUID,
) -> list[Resume]:
    statement = (
        select(Resume)
        .where(
            Resume.workspace_id == workspace_id,
        )
        .order_by(
            Resume.created_at.desc(),
        )
    )

    return list(
        db.scalars(statement).all()
    )


def get_resume_by_id(
    db: Session,
    resume_id: UUID,
) -> Resume | None:
    return db.get(
        Resume,
        resume_id,
    )

def get_active_resume(
    db: Session,
    workspace_id: UUID,
) -> Resume | None:
    statement = select(Resume).where(
        Resume.workspace_id == workspace_id,
        Resume.is_active.is_(True),
    )

    return db.scalar(statement)

def deactivate_all_resumes(
    db: Session,
    workspace_id: UUID,
) -> None:
    resumes = get_resumes_by_workspace_id(
        db,
        workspace_id,
    )

    for resume in resumes:
        resume.is_active = False

    db.flush()

def delete_resume(
    db: Session,
    resume: Resume,
) -> None:
    db.delete(resume)
    db.flush()
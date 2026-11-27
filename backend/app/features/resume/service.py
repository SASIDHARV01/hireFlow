from pathlib import Path
from uuid import UUID, uuid4
from app.features.ai_coach.tasks import (
    safe_delete_document_vectors,
)
from fastapi import UploadFile
from sqlalchemy.orm import Session
from app.features.resume.version_builder import (
    build_improved_resume_text,
)
from app.features.ai_coach.tasks import (
    safe_index_resume,
)
from app.features.auth.models import User
from app.features.resume.models import Resume
from app.features.resume.repository import (
    create_resume,
    get_next_resume_version,
)
from app.features.workspace.repository import get_workspace_by_user_id
from app.features.resume.extractor import (
    ResumeExtractionError,
    extract_resume_text,
)
from app.features.resume.comparison import (
    compare_resume_texts,
)
from app.features.resume.repository import (
    create_resume,
    get_next_resume_version,
    update_extracted_text,
    deactivate_all_resumes,
    delete_resume,
    get_active_resume,
    get_resume_by_id,
    get_resumes_by_workspace_id,
)
from uuid import UUID

from app.features.resume.repository import (
    create_resume,
    get_next_resume_version,
    get_resume_by_id,
    get_resumes_by_workspace_id,
    update_extracted_text,
)

from app.features.resume.improvement_service import (
    analyze_resume_improvements,
)

from app.features.job_description.repository import (
    get_job_description_by_id,
)

MAX_FILE_SIZE = 5 * 1024 * 1024

ALLOWED_EXTENSIONS = {
    ".pdf",
    ".docx",
}

ALLOWED_CONTENT_TYPES = {
    "application/pdf",
    "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
}

UPLOAD_ROOT = Path("storage/resumes")


class ResumeValidationError(Exception):
    pass


class WorkspaceNotFoundError(Exception):
    pass

class ResumeImprovementJobDescriptionNotFoundError(Exception):
    pass


class ResumeTextMissingError(Exception):
    pass


class JobDescriptionTextMissingError(Exception):
    pass

async def upload_resume(
    db: Session,
    *,
    current_user: User,
    file: UploadFile,
) -> Resume:
    workspace = get_workspace_by_user_id(
        db,
        current_user.id,
    )

    if workspace is None:
        raise WorkspaceNotFoundError

    if not file.filename:
        raise ResumeValidationError(
            "Resume filename is missing."
        )

    extension = Path(file.filename).suffix.lower()

    if extension not in ALLOWED_EXTENSIONS:
        raise ResumeValidationError(
            "Only PDF and DOCX resumes are supported."
        )

    if file.content_type not in ALLOWED_CONTENT_TYPES:
        raise ResumeValidationError(
            "Invalid resume file type."
        )

    workspace_directory = (
        UPLOAD_ROOT / str(workspace.id)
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
            while chunk := await file.read(1024 * 1024):
                file_size += len(chunk)

                if file_size > MAX_FILE_SIZE:
                    raise ResumeValidationError(
                        "Resume file must be 5 MB or smaller."
                    )

                output_file.write(chunk)
    except Exception:
        destination.unlink(missing_ok=True)
        raise

    try:
        extracted_text = extract_resume_text(destination)
        if not extracted_text:
            raise ResumeExtractionError(
                "No readable text could be extracted from the resume."
            )
    except ResumeExtractionError:
        destination.unlink(missing_ok=True)
        raise

    version = get_next_resume_version(
        db,
        workspace.id,
    )

    resume = create_resume(
        db,
        workspace_id=workspace.id,
        original_filename=file.filename,
        stored_filename=stored_filename,
        file_path=str(destination),
        content_type=file.content_type,
        file_size_bytes=file_size,
        version=version,
    )

    update_extracted_text(
        db,
        resume,
        extracted_text=extracted_text,
    )

    db.commit()
    db.refresh(resume)
    safe_index_resume(
    resume
    )
    return resume

class ResumeNotFoundError(Exception):
    pass

def list_user_resumes(
    db: Session,
    *,
    current_user: User,
) -> list[Resume]:
    workspace = get_workspace_by_user_id(
        db,
        current_user.id,
    )

    if workspace is None:
        raise WorkspaceNotFoundError

    return get_resumes_by_workspace_id(
        db,
        workspace.id,
    )

def get_user_resume(
    db: Session,
    *,
    current_user: User,
    resume_id: UUID,
) -> Resume:
    workspace = get_workspace_by_user_id(
        db,
        current_user.id,
    )

    if workspace is None:
        raise WorkspaceNotFoundError

    resume = get_resume_by_id(
        db,
        resume_id,
    )

    if (
        resume is None
        or resume.workspace_id != workspace.id
    ):
        raise ResumeNotFoundError

    return resume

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
    is_active: bool = False,
) -> Resume:
    resume = Resume(
    workspace_id=workspace_id,
    original_filename=original_filename,
    stored_filename=stored_filename,
    file_path=file_path,
    content_type=content_type,
    file_size_bytes=file_size_bytes,
    version=version,
    is_active=is_active,
)
    db.add(resume)
    db.flush()
    return resume

def set_active_resume(
    db: Session,
    *,
    current_user: User,
    resume_id: UUID,
) -> Resume:
    workspace = get_workspace_by_user_id(
        db,
        current_user.id,
    )

    if workspace is None:
        raise WorkspaceNotFoundError

    resume = get_resume_by_id(
        db,
        resume_id,
    )

    if (
        resume is None
        or resume.workspace_id != workspace.id
    ):
        raise ResumeNotFoundError

    deactivate_all_resumes(
        db,
        workspace.id,
    )

    resume.is_active = True

    db.add(resume)
    db.commit()
    db.refresh(resume)

    return resume

def remove_user_resume(
    db: Session,
    *,
    current_user: User,
    resume_id: UUID,
) -> None:
    workspace = get_workspace_by_user_id(
        db,
        current_user.id,
    )

    if workspace is None:
        raise WorkspaceNotFoundError

    resume = get_resume_by_id(
        db,
        resume_id,
    )

    if (
        resume is None
        or resume.workspace_id != workspace.id
    ):
        raise ResumeNotFoundError
    deleted_resume_id = resume.id
    deleted_workspace_id = resume.workspace_id
    was_active = resume.is_active

    file_path = Path(
        resume.file_path
    )
    deleted_resume_id = resume.id
    deleted_workspace_id = resume.workspace_id
    delete_resume(
        db,
        resume,
    )

    if was_active:
        remaining_resumes = get_resumes_by_workspace_id(
            db,
            workspace.id,
        )

        if remaining_resumes:
            remaining_resume = remaining_resumes[0]

            remaining_resume.is_active = True

            db.add(
                remaining_resume
            )

    db.commit()
    safe_delete_document_vectors(
    workspace_id=deleted_workspace_id,
    document_id=deleted_resume_id,
    document_type="resume",
    )
    if file_path.is_file():
        file_path.unlink()

def improve_user_resume(
    db: Session,
    *,
    current_user: User,
    resume_id: UUID,
    job_description_id: UUID,
) -> dict[str, object]:
    workspace = get_workspace_by_user_id(
        db,
        current_user.id,
    )

    if workspace is None:
        raise WorkspaceNotFoundError

    resume = get_resume_by_id(
        db,
        resume_id,
    )

    if (
        resume is None
        or resume.workspace_id != workspace.id
    ):
        raise ResumeNotFoundError

    job_description = get_job_description_by_id(
        db,
        job_description_id,
    )

    if (
        job_description is None
        or job_description.workspace_id != workspace.id
    ):
        raise ResumeImprovementJobDescriptionNotFoundError

    resume_text = resume.extracted_text

    if not resume_text:
        raise ResumeTextMissingError

    job_description_text = (
        job_description.normalized_text
        or job_description.raw_text
    )

    if not job_description_text:
        raise JobDescriptionTextMissingError

    result = analyze_resume_improvements(
        resume_text,
        job_description_text,
    )

    return {
        "resume_id": resume.id,
        "job_description_id": job_description.id,
        **result,
    }
def generate_improved_resume_version(
    db: Session,
    *,
    current_user: User,
    resume_id: UUID,
    job_description_id: UUID,
    ) -> Resume:
        workspace = get_workspace_by_user_id(
            db,
            current_user.id,
        )

        if workspace is None:
            raise WorkspaceNotFoundError

        resume = get_resume_by_id(
            db,
            resume_id,
        )

        if (
            resume is None
            or resume.workspace_id != workspace.id
        ):
            raise ResumeNotFoundError

        job_description = get_job_description_by_id(
            db,
            job_description_id,
        )

        if (
            job_description is None
            or job_description.workspace_id != workspace.id
        ):
            raise ResumeImprovementJobDescriptionNotFoundError

        if not resume.extracted_text:
            raise ResumeTextMissingError

        job_description_text = (
            job_description.normalized_text
            or job_description.raw_text
        )

        if not job_description_text:
            raise JobDescriptionTextMissingError

        improvement_result = analyze_resume_improvements(
            resume.extracted_text,
            job_description_text,
        )

        improved_text = build_improved_resume_text(
            resume.extracted_text
        )

        next_version = get_next_resume_version(
            db,
            workspace.id,
        )

        improved_resume = Resume(
            workspace_id=workspace.id,
            original_filename=resume.original_filename,
            stored_filename=f"generated-{uuid4()}.txt",
            file_path="",
            content_type="text/plain",
            file_size_bytes=len(
                improved_text.encode("utf-8")
            ),
            extracted_text=improved_text,
            version=next_version,
            is_active=False,
        )

        db.add(improved_resume)
        db.commit()
        db.refresh(improved_resume)

        safe_index_resume(
            improved_resume
        )

        return improved_resume
def compare_resume_versions(
    db: Session,
    *,
    current_user: User,
    original_resume_id: UUID,
    improved_resume_id: UUID,
) -> dict[str, object]:
    workspace = get_workspace_by_user_id(
        db,
        current_user.id,
    )

    if workspace is None:
        raise WorkspaceNotFoundError

    original_resume = get_resume_by_id(
        db,
        original_resume_id,
    )

    improved_resume = get_resume_by_id(
        db,
        improved_resume_id,
    )

    if (
        original_resume is None
        or original_resume.workspace_id != workspace.id
    ):
        raise ResumeNotFoundError

    if (
        improved_resume is None
        or improved_resume.workspace_id != workspace.id
    ):
        raise ResumeNotFoundError

    if not original_resume.extracted_text:
        raise ResumeTextMissingError

    if not improved_resume.extracted_text:
        raise ResumeTextMissingError

    comparison = compare_resume_texts(
        original_resume.extracted_text,
        improved_resume.extracted_text,
    )

    return {
        "original_resume_id": original_resume.id,
        "improved_resume_id": improved_resume.id,
        **comparison,
    }
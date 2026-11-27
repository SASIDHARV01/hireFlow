import logging

from app.features.ai_coach.context_indexer import (
    index_analysis,
    index_job_description,
    index_resume,
    index_roadmap,
)
from app.features.ai_coach.indexer import (
    delete_document_vectors,
)


logger = logging.getLogger(__name__)


def safe_index_resume(resume) -> None:
    try:
        index_resume(resume)

    except Exception:
        logger.exception(
            "Failed to index resume %s",
            resume.id,
        )


def safe_index_job_description(
    job_description,
) -> None:
    try:
        index_job_description(
            job_description
        )

    except Exception:
        logger.exception(
            "Failed to index job description %s",
            job_description.id,
        )


def safe_index_analysis(analysis) -> None:
    try:
        index_analysis(
            analysis
        )

    except Exception:
        logger.exception(
            "Failed to index analysis %s",
            analysis.id,
        )


def safe_index_roadmap(roadmap) -> None:
    try:
        index_roadmap(
            roadmap
        )

    except Exception:
        logger.exception(
            "Failed to index roadmap %s",
            roadmap.id,
        )


def safe_delete_document_vectors(
    *,
    workspace_id,
    document_id,
    document_type: str,
) -> None:
    try:
        delete_document_vectors(
            workspace_id=workspace_id,
            document_id=document_id,
            document_type=document_type,
        )

    except Exception:
        logger.exception(
            "Failed to delete %s vectors for %s",
            document_type,
            document_id,
        )
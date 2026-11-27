from app.features.ai_coach.indexer import (
    index_document,
)


def index_resume(
    resume,
) -> int:
    if not resume.extracted_text:
        return 0

    return index_document(
        workspace_id=resume.workspace_id,
        document_id=resume.id,
        document_type="resume",
        text=resume.extracted_text,
    )


def index_job_description(
    job_description,
) -> int:
    text = (
        job_description.normalized_text
        or job_description.raw_text
    )

    if not text:
        return 0

    return index_document(
        workspace_id=job_description.workspace_id,
        document_id=job_description.id,
        document_type="job_description",
        text=text,
    )


def index_analysis(
    analysis,
) -> int:
    content = f"""
Match score: {analysis.match_score}

Strengths:
{analysis.strengths or ""}

Weaknesses:
{analysis.weaknesses or ""}

Matched skills:
{", ".join(analysis.matched_skills or [])}

Missing skills:
{", ".join(analysis.missing_skills or [])}
"""

    return index_document(
        workspace_id=analysis.workspace_id,
        document_id=analysis.id,
        document_type="analysis",
        text=content,
    )


def index_roadmap(
    roadmap,
) -> int:
    items = []

    for item in roadmap.items:
        items.append(
            (
                f"{item.position}. "
                f"{item.skill}: "
                f"{item.description or item.title}. "
                f"Status: {item.status}"
            )
        )

    content = "\n".join(
        items
    )

    if not content:
        return 0

    return index_document(
        workspace_id=roadmap.workspace_id,
        document_id=roadmap.id,
        document_type="roadmap",
        text=content,
    )
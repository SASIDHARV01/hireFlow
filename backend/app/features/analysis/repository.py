from uuid import UUID
from sqlalchemy.orm import Session
from sqlalchemy import select
from app.features.analysis.models import Analysis


def create_analysis(
    db: Session,
    *,
    workspace_id: UUID,
    resume_id: UUID,
    job_description_id: UUID,
) -> Analysis:
    analysis = Analysis(
        workspace_id=workspace_id,
        resume_id=resume_id,
        job_description_id=job_description_id,
        status="pending",
    )

    db.add(analysis)
    db.flush()

    return analysis
def get_analyses_by_workspace_id(
    db: Session,
    workspace_id: UUID,
) -> list[Analysis]:
    statement = (
        select(Analysis)
        .where(
            Analysis.workspace_id == workspace_id,
        )
        .order_by(
            Analysis.created_at.desc(),
        )
    )

    return list(
        db.scalars(statement).all()
    )


def get_analysis_by_id(
    db: Session,
    analysis_id: UUID,
) -> Analysis | None:
    return db.get(
        Analysis,
        analysis_id,
    )
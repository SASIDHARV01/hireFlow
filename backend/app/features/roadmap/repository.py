from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.features.roadmap.models import (
    Roadmap,
    RoadmapItem,
)


def create_roadmap(
    db: Session,
    *,
    roadmap: Roadmap,
) -> Roadmap:
    db.add(roadmap)
    db.flush()

    return roadmap


def create_roadmap_item(
    db: Session,
    *,
    item: RoadmapItem,
) -> RoadmapItem:
    db.add(item)
    db.flush()

    return item


def get_roadmaps_by_workspace_id(
    db: Session,
    workspace_id: UUID,
) -> list[Roadmap]:
    statement = (
        select(Roadmap)
        .where(
            Roadmap.workspace_id == workspace_id,
        )
        .order_by(
            Roadmap.created_at.desc(),
        )
    )

    return list(
        db.scalars(statement).unique().all()
    )


def get_roadmap_by_id(
    db: Session,
    roadmap_id: UUID,
) -> Roadmap | None:
    return db.get(
        Roadmap,
        roadmap_id,
    )


def get_roadmap_item_by_id(
    db: Session,
    item_id: UUID,
) -> RoadmapItem | None:
    return db.get(
        RoadmapItem,
        item_id,
    )


def get_roadmap_by_analysis_id(
    db: Session,
    analysis_id: UUID,
) -> Roadmap | None:
    statement = select(Roadmap).where(
        Roadmap.analysis_id == analysis_id
    )

    return db.scalar(statement)
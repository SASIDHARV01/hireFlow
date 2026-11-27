from sqlalchemy.orm import Session
from uuid import UUID
from app.features.analysis.repository import (
    get_analysis_by_id,
)
from datetime import datetime, timezone
from app.features.auth.models import User
from app.features.roadmap.models import (
    Roadmap,
    RoadmapItem,
)
from app.features.ai_coach.tasks import (
    safe_index_roadmap,
)
from app.features.workspace.repository import (
    get_workspace_by_user_id,
)
from app.features.roadmap.repository import (
    create_roadmap,
    create_roadmap_item,
    get_roadmap_by_id,
    get_roadmap_item_by_id,
    get_roadmaps_by_workspace_id,
    get_roadmap_by_analysis_id,
)

class RoadmapItemNotFoundError(Exception):
    pass

class RoadmapWorkspaceNotFoundError(Exception):
    pass


class RoadmapAnalysisNotFoundError(Exception):
    pass

class RoadmapAlreadyExistsError(Exception):
    pass

class RoadmapAnalysisIncompleteError(Exception):
    pass

class RoadmapNotFoundError(Exception):
    pass

def generate_user_roadmap(
    db: Session,
    *,
    current_user: User,
    analysis_id: UUID,
) -> Roadmap:
    workspace = get_workspace_by_user_id(
        db,
        current_user.id,
    )

    if workspace is None:
        raise RoadmapWorkspaceNotFoundError

    analysis = get_analysis_by_id(
        db,
        analysis_id,
    )

    if (
        analysis is None
        or analysis.workspace_id != workspace.id
    ):
        raise RoadmapAnalysisNotFoundError

    # Serialize generation for this analysis before checking for an existing plan.
    db.refresh(analysis, with_for_update=True)
    if get_roadmap_by_analysis_id(db, analysis.id) is not None:
        raise RoadmapAlreadyExistsError

    learning_plan = analysis.learning_plan

    if not learning_plan:
        raise RoadmapAnalysisIncompleteError

    roadmap = Roadmap(
        workspace_id=workspace.id,
        analysis_id=analysis.id,
        title="Personalized Career Roadmap",
        status="active",
    )

    create_roadmap(
        db,
        roadmap=roadmap,
    )

    for item in learning_plan:
        roadmap_item = RoadmapItem(
            roadmap_id=roadmap.id,
            skill=str(
                item.get(
                    "skill",
                    "unknown",
                )
            ),
            title=f"Learn {item.get('skill', 'skill')}",
            description=str(
                item.get(
                    "goal",
                    "",
                )
            ),
            priority=str(
                item.get(
                    "priority",
                    "low",
                )
            ),
            estimated_days=int(
                item.get(
                    "estimated_days",
                    3,
                )
            ),
            position=int(
                item.get(
                    "order",
                    1,
                )
            ),
            status="not_started",
        )

        create_roadmap_item(
            db,
            item=roadmap_item,
        )

    db.commit()
    db.refresh(roadmap)
    safe_index_roadmap(
        roadmap
    )

    return roadmap

def list_user_roadmaps(
    db: Session,
    *,
    current_user: User,
) -> list[Roadmap]:
    workspace = get_workspace_by_user_id(
        db,
        current_user.id,
    )

    if workspace is None:
        raise RoadmapWorkspaceNotFoundError

    return get_roadmaps_by_workspace_id(
        db,
        workspace.id,
    )


def get_user_roadmap(
    db: Session,
    *,
    current_user: User,
    roadmap_id: UUID,
) -> Roadmap:
    workspace = get_workspace_by_user_id(
        db,
        current_user.id,
    )

    if workspace is None:
        raise RoadmapWorkspaceNotFoundError

    roadmap = get_roadmap_by_id(
        db,
        roadmap_id,
    )

    if (
        roadmap is None
        or roadmap.workspace_id != workspace.id
    ):
        raise RoadmapNotFoundError

    return roadmap

def calculate_roadmap_progress(
    roadmap: Roadmap,
) -> float:
    if not roadmap.items:
        return 0.0

    completed_items = sum(
        1
        for item in roadmap.items
        if item.status == "completed"
    )

    progress = (
        completed_items
        / len(roadmap.items)
    ) * 100

    return round(progress, 2)

def update_user_roadmap_item_status(
    db: Session,
    *,
    current_user: User,
    roadmap_id: UUID,
    item_id: UUID,
    new_status: str,
) -> RoadmapItem:
    workspace = get_workspace_by_user_id(
        db,
        current_user.id,
    )

    if workspace is None:
        raise RoadmapWorkspaceNotFoundError

    roadmap = get_roadmap_by_id(
        db,
        roadmap_id,
    )

    if (
        roadmap is None
        or roadmap.workspace_id != workspace.id
    ):
        raise RoadmapNotFoundError

    item = get_roadmap_item_by_id(
        db,
        item_id,
    )

    if (
        item is None
        or item.roadmap_id != roadmap.id
    ):
        raise RoadmapItemNotFoundError

    previous_status = item.status

    item.status = new_status

    if new_status == "in_progress" and item.started_at is None:
        item.started_at = datetime.now(timezone.utc)

    if new_status == "completed":
        if item.started_at is None:
            item.started_at = datetime.now(timezone.utc)

        item.completed_at = datetime.now(timezone.utc)

    elif previous_status == "completed" and new_status != "completed":
        item.completed_at = None

    db.flush()

    all_completed = all(
        roadmap_item.status == "completed"
        for roadmap_item in roadmap.items
    )

    any_started = any(
        roadmap_item.status in {
            "in_progress",
            "completed",
        }
        for roadmap_item in roadmap.items
    )

    if all_completed and roadmap.items:
        roadmap.status = "completed"
    elif any_started:
        roadmap.status = "in_progress"
    else:
        roadmap.status = "active"
    db.add(item)
    db.add(roadmap)

    db.commit()
    db.refresh(item)
    db.refresh(roadmap)

    safe_index_roadmap(
        roadmap
    )
    return item

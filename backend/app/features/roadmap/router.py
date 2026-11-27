from typing import Annotated
from uuid import UUID

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    status,
)
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.features.auth.dependencies import (
    get_current_user,
)
from app.features.auth.models import User
from app.features.roadmap.schemas import (
    RoadmapResponse,
)
from app.features.roadmap.service import (
    RoadmapAnalysisIncompleteError,
    RoadmapAnalysisNotFoundError,
    RoadmapItemNotFoundError,
    RoadmapNotFoundError,
    RoadmapWorkspaceNotFoundError,
    RoadmapAlreadyExistsError,
    generate_user_roadmap,
    get_user_roadmap,
    list_user_roadmaps,
    update_user_roadmap_item_status,
)
from app.features.roadmap.schemas import (
    RoadmapItemResponse,
    RoadmapItemStatusUpdate,
    RoadmapResponse,
)

router = APIRouter(
    prefix="/api/v1/roadmaps",
    tags=["Roadmaps"],
)


@router.post(
    "/from-analysis/{analysis_id}",
    response_model=RoadmapResponse,
    status_code=status.HTTP_201_CREATED,
)
def generate_roadmap(
    analysis_id: UUID,
    current_user: Annotated[
        User,
        Depends(get_current_user),
    ],
    db: Annotated[
        Session,
        Depends(get_db),
    ],
) -> RoadmapResponse:
    try:
        roadmap = generate_user_roadmap(
            db,
            current_user=current_user,
            analysis_id=analysis_id,
        )

    except RoadmapWorkspaceNotFoundError:
        raise HTTPException(
            status_code=404,
            detail="Workspace not found.",
        )

    except RoadmapAnalysisNotFoundError:
        raise HTTPException(
            status_code=404,
            detail="Analysis not found.",
        )

    except RoadmapAnalysisIncompleteError:
        raise HTTPException(
            status_code=422,
            detail="Analysis does not contain a learning plan.",
        )
    except RoadmapAlreadyExistsError:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A roadmap already exists for this analysis.",
        )

    return RoadmapResponse.model_validate(
        roadmap
    )

@router.get(
    "",
    response_model=list[RoadmapResponse],
)
def list_roadmaps(
    current_user: Annotated[
        User,
        Depends(get_current_user),
    ],
    db: Annotated[
        Session,
        Depends(get_db),
    ],
) -> list[RoadmapResponse]:
    try:
        roadmaps = list_user_roadmaps(
            db,
            current_user=current_user,
        )

    except RoadmapWorkspaceNotFoundError:
        raise HTTPException(
            status_code=404,
            detail="Workspace not found.",
        )

    return [
        RoadmapResponse.model_validate(
            roadmap
        )
        for roadmap in roadmaps
    ]

@router.get(
    "/{roadmap_id}",
    response_model=RoadmapResponse,
)
def get_roadmap(
    roadmap_id: UUID,
    current_user: Annotated[
        User,
        Depends(get_current_user),
    ],
    db: Annotated[
        Session,
        Depends(get_db),
    ],
) -> RoadmapResponse:
    try:
        roadmap = get_user_roadmap(
            db,
            current_user=current_user,
            roadmap_id=roadmap_id,
        )

    except RoadmapWorkspaceNotFoundError:
        raise HTTPException(
            status_code=404,
            detail="Workspace not found.",
        )

    except RoadmapNotFoundError:
        raise HTTPException(
            status_code=404,
            detail="Roadmap not found.",
        )

    return RoadmapResponse.model_validate(
        roadmap
    )

@router.patch(
    "/{roadmap_id}/items/{item_id}",
    response_model=RoadmapItemResponse,
)
def update_roadmap_item_status(
    roadmap_id: UUID,
    item_id: UUID,
    payload: RoadmapItemStatusUpdate,
    current_user: Annotated[
        User,
        Depends(get_current_user),
    ],
    db: Annotated[
        Session,
        Depends(get_db),
    ],
) -> RoadmapItemResponse:
    try:
        item = update_user_roadmap_item_status(
            db,
            current_user=current_user,
            roadmap_id=roadmap_id,
            item_id=item_id,
            new_status=payload.status,
        )

    except RoadmapWorkspaceNotFoundError:
        raise HTTPException(
            status_code=404,
            detail="Workspace not found.",
        )

    except RoadmapNotFoundError:
        raise HTTPException(
            status_code=404,
            detail="Roadmap not found.",
        )

    except RoadmapItemNotFoundError:
        raise HTTPException(
            status_code=404,
            detail="Roadmap item not found.",
        )

    return RoadmapItemResponse.model_validate(
        item
    )
from typing import Annotated
from uuid import UUID

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
)
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.features.ai_coach.schemas import (
    CareerCoachChatRequest,
    CareerCoachChatResponse,
)
from app.features.ai_coach.service import (
    CoachSessionNotFoundError,
    CoachWorkspaceNotFoundError,
    chat_with_career_coach,
)
from app.features.auth.dependencies import (
    get_current_user,
)
from app.features.auth.models import User
from app.features.ai_coach.schemas import (
    CareerCoachChatRequest,
    CareerCoachChatResponse,
    ChatSessionDetailResponse,
    ChatSessionSummaryResponse,
)
from app.features.ai_coach.service import (
    CoachSessionNotFoundError,
    CoachWorkspaceNotFoundError,
    chat_with_career_coach,
    get_user_chat_session,
    list_user_chat_sessions,
    remove_user_chat_session,
)


router = APIRouter(
    prefix="/api/v1/ai-coach",
    tags=["AI Coach"],
)


@router.post(
    "/chat",
    response_model=CareerCoachChatResponse,
)
def chat(
    payload: CareerCoachChatRequest,
    current_user: Annotated[
        User,
        Depends(get_current_user),
    ],
    db: Annotated[
        Session,
        Depends(get_db),
    ],
) -> CareerCoachChatResponse:
    try:
        result = chat_with_career_coach(
            db,
            current_user=current_user,
            message=payload.message,
            session_id=payload.session_id,
        )

    except CoachWorkspaceNotFoundError:
        raise HTTPException(
            status_code=404,
            detail="Workspace not found.",
        )

    except CoachSessionNotFoundError:
        raise HTTPException(
            status_code=404,
            detail="Chat session not found.",
        )

    return CareerCoachChatResponse.model_validate(
        result
    )

@router.get(
    "/sessions",
    response_model=list[ChatSessionSummaryResponse],
)
def list_chat_sessions(
    current_user: Annotated[
        User,
        Depends(get_current_user),
    ],
    db: Annotated[
        Session,
        Depends(get_db),
    ],
) -> list[ChatSessionSummaryResponse]:
    try:
        sessions = list_user_chat_sessions(
            db,
            current_user=current_user,
        )

    except CoachWorkspaceNotFoundError:
        raise HTTPException(
            status_code=404,
            detail="Workspace not found.",
        )

    return [
        ChatSessionSummaryResponse.model_validate(
            session
        )
        for session in sessions
    ]

@router.get(
    "/sessions/{session_id}",
    response_model=ChatSessionDetailResponse,
)
def get_chat_session(
    session_id: UUID,
    current_user: Annotated[
        User,
        Depends(get_current_user),
    ],
    db: Annotated[
        Session,
        Depends(get_db),
    ],
) -> ChatSessionDetailResponse:
    try:
        session = get_user_chat_session(
            db,
            current_user=current_user,
            session_id=session_id,
        )

    except CoachWorkspaceNotFoundError:
        raise HTTPException(
            status_code=404,
            detail="Workspace not found.",
        )

    except CoachSessionNotFoundError:
        raise HTTPException(
            status_code=404,
            detail="Chat session not found.",
        )

    return ChatSessionDetailResponse.model_validate(
        session
    )

@router.delete(
    "/sessions/{session_id}",
    status_code=204,
)
def delete_chat_session_endpoint(
    session_id: UUID,
    current_user: Annotated[
        User,
        Depends(get_current_user),
    ],
    db: Annotated[
        Session,
        Depends(get_db),
    ],
) -> None:
    try:
        remove_user_chat_session(
            db,
            current_user=current_user,
            session_id=session_id,
        )

    except CoachWorkspaceNotFoundError:
        raise HTTPException(
            status_code=404,
            detail="Workspace not found.",
        )

    except CoachSessionNotFoundError:
        raise HTTPException(
            status_code=404,
            detail="Chat session not found.",
        )
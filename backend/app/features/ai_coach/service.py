from datetime import datetime, timezone
from uuid import UUID

from sqlalchemy.orm import Session

from app.features.ai_coach.llm_client import (
    generate_coach_response,
)
from app.features.ai_coach.prompt_builder import (
    build_career_coach_prompt,
)
from app.features.ai_coach.repository import (
    create_chat_message,
    create_chat_session,
    delete_chat_session,
    get_chat_session_by_id,
    get_chat_sessions_by_workspace_id,
    get_session_messages,
)
from app.features.ai_coach.retriever import (
    retrieve_context,
)
from app.features.auth.models import User
from app.features.workspace.repository import (
    get_workspace_by_user_id,
)


class CoachWorkspaceNotFoundError(Exception):
    pass


class CoachSessionNotFoundError(Exception):
    pass


def chat_with_career_coach(
    db: Session,
    *,
    current_user: User,
    message: str,
    session_id: UUID | None,
) -> dict[str, object]:
    workspace = get_workspace_by_user_id(
        db,
        current_user.id,
    )

    if workspace is None:
        raise CoachWorkspaceNotFoundError

    if session_id is None:
        session = create_chat_session(
            db,
            workspace_id=workspace.id,
            title=message[:80],
        )

        previous_messages = []

    else:
        session = get_chat_session_by_id(
            db,
            session_id,
        )

        if (
            session is None
            or session.workspace_id != workspace.id
        ):
            raise CoachSessionNotFoundError

        previous_messages = get_session_messages(
            db,
            session.id,
        )

    conversation_history = [
        {
            "role": previous_message.role,
            "content": previous_message.content,
        }
        for previous_message in previous_messages[-10:]
        if previous_message.role in {
            "user",
            "assistant",
        }
    ]

    create_chat_message(
        db,
        session_id=session.id,
        role="user",
        content=message,
    )

    try:
        contexts = retrieve_context(
            workspace_id=workspace.id,
            query=message,
            limit=5,
        )

        prompt = build_career_coach_prompt(
            question=message,
            contexts=contexts,
            conversation_history=conversation_history,
        )

        answer = generate_coach_response(
            prompt
        )

        create_chat_message(
            db,
            session_id=session.id,
            role="assistant",
            content=answer,
        )

        session.updated_at = datetime.now(timezone.utc)
        db.add(session)
        db.commit()

    except Exception:
        db.rollback()
        raise

    return {
        "session_id": session.id,
        "response": answer,
        "sources": contexts,
    }


def list_user_chat_sessions(
    db: Session,
    *,
    current_user: User,
) -> list:
    workspace = get_workspace_by_user_id(
        db,
        current_user.id,
    )

    if workspace is None:
        raise CoachWorkspaceNotFoundError

    return get_chat_sessions_by_workspace_id(
        db,
        workspace.id,
    )


def get_user_chat_session(
    db: Session,
    *,
    current_user: User,
    session_id: UUID,
):
    workspace = get_workspace_by_user_id(
        db,
        current_user.id,
    )

    if workspace is None:
        raise CoachWorkspaceNotFoundError

    session = get_chat_session_by_id(
        db,
        session_id,
    )

    if (
        session is None
        or session.workspace_id != workspace.id
    ):
        raise CoachSessionNotFoundError

    return session


def remove_user_chat_session(
    db: Session,
    *,
    current_user: User,
    session_id: UUID,
) -> None:
    workspace = get_workspace_by_user_id(
        db,
        current_user.id,
    )

    if workspace is None:
        raise CoachWorkspaceNotFoundError

    session = get_chat_session_by_id(
        db,
        session_id,
    )

    if (
        session is None
        or session.workspace_id != workspace.id
    ):
        raise CoachSessionNotFoundError

    delete_chat_session(
        db,
        session,
    )

    db.commit()

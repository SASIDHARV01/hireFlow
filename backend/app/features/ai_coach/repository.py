from datetime import datetime, timezone
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.features.ai_coach.models import (
    ChatMessage,
    ChatSession,
)



def create_chat_session(
    db: Session,
    *,
    workspace_id: UUID,
    title: str | None = None,
) -> ChatSession:
    session = ChatSession(
        workspace_id=workspace_id,
        title=title,
    )

    db.add(session)
    db.flush()

    return session


def get_chat_session_by_id(
    db: Session,
    session_id: UUID,
) -> ChatSession | None:
    return db.get(
        ChatSession,
        session_id,
    )


def create_chat_message(
    db: Session,
    *,
    session_id: UUID,
    role: str,
    content: str,
) -> ChatMessage:
    message = ChatMessage(
        session_id=session_id,
        role=role,
        content=content,
        # PostgreSQL now() is transaction-scoped. Explicit timestamps preserve
        # user/assistant ordering when both messages commit together.
        created_at=datetime.now(timezone.utc),
    )

    db.add(message)
    db.flush()

    return message


def get_session_messages(
    db: Session,
    session_id: UUID,
) -> list[ChatMessage]:
    statement = (
        select(ChatMessage)
        .where(
            ChatMessage.session_id == session_id
        )
        .order_by(
            ChatMessage.created_at.asc()
        )
    )

    return list(
        db.scalars(statement).all()
    )

def get_chat_sessions_by_workspace_id(
    db: Session,
    workspace_id: UUID,
) -> list[ChatSession]:
    statement = (
        select(ChatSession)
        .where(
            ChatSession.workspace_id == workspace_id
        )
        .order_by(
            ChatSession.updated_at.desc()
        )
    )

    return list(
        db.scalars(statement).all()
    )


def delete_chat_session(
    db: Session,
    session: ChatSession,
) -> None:
    db.delete(session)

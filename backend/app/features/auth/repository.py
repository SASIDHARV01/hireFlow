from sqlalchemy import select
from sqlalchemy.orm import Session
from uuid import UUID
from app.features.auth.models import User


def get_user_by_email(
    db: Session,
    email: str,
) -> User | None:
    statement = select(User).where(
        User.email == email,
    )

    return db.scalar(statement)


def create_user(
    db: Session,
    *,
    full_name: str,
    email: str,
    hashed_password: str,
) -> User:
    user = User(
        full_name=full_name,
        email=email,
        hashed_password=hashed_password,
    )

    db.add(user)
    db.flush()

    return user

def get_user_by_id(
    db: Session,
    user_id: UUID,
) -> User | None:
    return db.get(User, user_id)
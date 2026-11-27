from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from app.shared.security.jwt import create_access_token
from app.shared.security.password import verify_password
from app.features.auth.models import User
from app.features.auth.repository import (
    create_user,
    get_user_by_email,
)
from app.features.auth.schemas import RegisterRequest
from app.features.workspace.repository import create_workspace
from app.shared.security.password import hash_password


class EmailAlreadyRegisteredError(Exception):
    pass


def register_user(
    db: Session,
    data: RegisterRequest,
) -> User:
    normalized_email = data.email.lower()

    existing_user = get_user_by_email(
        db,
        normalized_email,
    )

    if existing_user is not None:
        raise EmailAlreadyRegisteredError

    hashed_password = hash_password(
        data.password,
    )

    try:
        user = create_user(
            db,
            full_name=data.full_name.strip(),
            email=normalized_email,
            hashed_password=hashed_password,
        )

        create_workspace(
            db,
            user_id=user.id,
        )

        db.commit()
        db.refresh(user)

        return user

    except IntegrityError:
        db.rollback()
        raise EmailAlreadyRegisteredError
    except Exception:
        db.rollback()
        raise
class InvalidCredentialsError(Exception):
    pass


def authenticate_user(
    db: Session,
    *,
    email: str,
    password: str,
) -> str:
    normalized_email = email.lower()

    user = get_user_by_email(
        db,
        normalized_email,
    )

    if user is None:
        raise InvalidCredentialsError

    if not verify_password(
        password,
        user.hashed_password,
    ):
        raise InvalidCredentialsError

    return create_access_token(user.id)
import unittest
from datetime import UTC, datetime, timedelta
from typing import Annotated
from unittest.mock import Mock, patch
from uuid import uuid4

from fastapi import Depends, FastAPI
from fastapi.testclient import TestClient
from jose import jwt

from app.core.config import settings
from app.db.database import get_db
from app.features.auth.dependencies import get_current_user
from app.features.auth.models import User
from app.shared.security.jwt import create_access_token, decode_access_token


class AuthSecurityTests(unittest.TestCase):
    def setUp(self):
        app = FastAPI()

        @app.get("/protected")
        def protected(
            current_user: Annotated[User, Depends(get_current_user)],
        ):
            return {"id": str(current_user.id)}

        app.dependency_overrides[get_db] = lambda: Mock()
        self.client = TestClient(app)

    def test_access_token_round_trip(self):
        user_id = uuid4()
        self.assertEqual(decode_access_token(create_access_token(user_id)), user_id)

    def test_expired_token_is_rejected(self):
        token = jwt.encode(
            {
                "sub": str(uuid4()),
                "exp": datetime.now(UTC) - timedelta(seconds=1),
            },
            settings.jwt_secret,
            algorithm=settings.jwt_algorithm,
        )
        self.assertIsNone(decode_access_token(token))

    def test_missing_and_invalid_credentials_return_bearer_challenge(self):
        for headers in ({}, {"Authorization": "Bearer invalid"}):
            with self.subTest(headers=headers):
                response = self.client.get("/protected", headers=headers)
                self.assertEqual(response.status_code, 401)
                self.assertEqual(response.headers["www-authenticate"], "Bearer")

    def test_token_for_deleted_user_is_rejected(self):
        with patch(
            "app.features.auth.dependencies.get_user_by_id",
            return_value=None,
        ):
            response = self.client.get(
                "/protected",
                headers={"Authorization": f"Bearer {create_access_token(uuid4())}"},
            )
        self.assertEqual(response.status_code, 401)
        self.assertEqual(response.headers["www-authenticate"], "Bearer")


if __name__ == "__main__":
    unittest.main()

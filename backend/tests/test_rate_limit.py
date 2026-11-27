import unittest
from types import SimpleNamespace
from unittest.mock import Mock, patch

from fastapi import FastAPI, HTTPException
from fastapi.testclient import TestClient
from redis.exceptions import RedisError

from app.core.config import settings
from app.core.rate_limit import enforce_auth_rate_limit
from app.db.database import get_db
from app.features.auth.router import router as auth_router


class RateLimitTests(unittest.TestCase):
    def setUp(self):
        self.request = SimpleNamespace(
            client=SimpleNamespace(host="203.0.113.25")
        )

    @staticmethod
    def redis_client(results):
        client = Mock()
        pipeline = client.pipeline.return_value
        pipeline.incr.return_value = pipeline
        pipeline.expire.return_value = pipeline
        pipeline.execute.return_value = results
        return client, pipeline

    def test_disabled_rate_limit_does_not_connect_to_redis(self):
        with patch.object(settings, "auth_rate_limit_enabled", False), patch(
            "app.core.rate_limit.get_rate_limit_client"
        ) as get_client:
            enforce_auth_rate_limit(self.request, email="user@example.com")
        get_client.assert_not_called()

    def test_allowed_attempt_increments_hashed_ip_and_account_keys(self):
        client, pipeline = self.redis_client([1, True, 1, True])
        with patch.object(settings, "auth_rate_limit_enabled", True), patch(
            "app.core.rate_limit.get_rate_limit_client",
            return_value=client,
        ):
            enforce_auth_rate_limit(self.request, email="User@Example.com")

        keys = [call.args[0] for call in pipeline.incr.call_args_list]
        self.assertEqual(len(keys), 2)
        self.assertTrue(all("203.0.113.25" not in key for key in keys))
        self.assertTrue(all("user@example.com" not in key for key in keys))
        self.assertEqual(pipeline.expire.call_count, 2)

    def test_exceeded_limit_returns_retry_after(self):
        client, _ = self.redis_client([11, True, 2, True])
        client.ttl.return_value = 42
        with patch.object(settings, "auth_rate_limit_enabled", True), patch(
            "app.core.rate_limit.get_rate_limit_client",
            return_value=client,
        ):
            with self.assertRaises(HTTPException) as error:
                enforce_auth_rate_limit(self.request, email="user@example.com")
        self.assertEqual(error.exception.status_code, 429)
        self.assertEqual(error.exception.headers, {"Retry-After": "42"})

    def test_redis_failure_is_local_fail_open_and_production_fail_closed(self):
        client, _ = self.redis_client([])
        client.pipeline.return_value.execute.side_effect = RedisError("unavailable")
        with patch.object(settings, "auth_rate_limit_enabled", True), patch(
            "app.core.rate_limit.get_rate_limit_client",
            return_value=client,
        ):
            with patch.object(settings, "app_env", "development"):
                enforce_auth_rate_limit(self.request, email="user@example.com")
            with patch.object(settings, "app_env", "production"):
                with self.assertRaises(HTTPException) as error:
                    enforce_auth_rate_limit(self.request, email="user@example.com")
        self.assertEqual(error.exception.status_code, 503)


class AuthRateLimitWiringTests(unittest.TestCase):
    def setUp(self):
        app = FastAPI()
        app.include_router(auth_router)
        app.dependency_overrides[get_db] = lambda: Mock()
        self.client = TestClient(app)

    def test_login_invokes_rate_limit_before_authentication(self):
        events = []
        with patch(
            "app.features.auth.router.enforce_auth_rate_limit",
            side_effect=lambda *args, **kwargs: events.append("rate_limit"),
        ) as limiter, patch(
            "app.features.auth.router.authenticate_user",
            side_effect=lambda *args, **kwargs: (
                events.append("authenticate") or "token"
            ),
        ) as authenticate:
            response = self.client.post(
                "/api/v1/auth/login",
                json={"email": "user@example.com", "password": "password"},
            )
        self.assertEqual(response.status_code, 200)
        limiter.assert_called_once()
        authenticate.assert_called_once()
        self.assertEqual(events, ["rate_limit", "authenticate"])

    def test_registration_invokes_rate_limit(self):
        user = SimpleNamespace(
            id="d24575b4-d433-4f9e-b6e5-45f1626045cc",
            full_name="Test User",
            email="user@example.com",
        )
        with patch(
            "app.features.auth.router.enforce_auth_rate_limit"
        ) as limiter, patch(
            "app.features.auth.router.register_user",
            return_value=user,
        ):
            response = self.client.post(
                "/api/v1/auth/register",
                json={
                    "full_name": "Test User",
                    "email": "user@example.com",
                    "password": "password",
                },
            )
        self.assertEqual(response.status_code, 201)
        limiter.assert_called_once()


if __name__ == "__main__":
    unittest.main()

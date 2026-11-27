import unittest
from unittest.mock import Mock, patch

from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy.pool import NullPool

from app.core import health
from app.core.config import settings


class ReadinessCheckTests(unittest.TestCase):
    def test_all_dependencies_are_ready(self):
        checks = {
            "postgresql": Mock(),
            "redis": Mock(),
            "qdrant": Mock(),
        }
        self.assertEqual(
            health.run_readiness_checks(checks),
            {
                "postgresql": "ready",
                "redis": "ready",
                "qdrant": "ready",
            },
        )
        for check in checks.values():
            check.assert_called_once_with()

    def test_failure_is_sanitized_in_result_and_log(self):
        def fail():
            raise RuntimeError("secret-host-and-credential")

        with patch("app.core.health.logger") as logger:
            result = health.run_readiness_checks(
                {
                    "postgresql": Mock(),
                    "redis": fail,
                    "qdrant": Mock(),
                }
            )
        self.assertEqual(result["redis"], "unavailable")
        logged = repr(logger.warning.call_args)
        self.assertIn("RuntimeError", logged)
        self.assertIn("redis", logged)
        self.assertNotIn("secret-host-and-credential", logged)

    def test_readiness_clients_use_bounded_timeouts(self):
        health.get_readiness_postgres_engine.cache_clear()
        health.get_readiness_redis_client.cache_clear()
        health.get_readiness_qdrant_client.cache_clear()
        self.addCleanup(health.get_readiness_postgres_engine.cache_clear)
        self.addCleanup(health.get_readiness_redis_client.cache_clear)
        self.addCleanup(health.get_readiness_qdrant_client.cache_clear)

        with patch("app.core.health.create_engine") as create_engine, patch(
            "app.core.health.Redis.from_url"
        ) as redis_from_url, patch(
            "app.core.health.QdrantClient"
        ) as qdrant_client:
            health.get_readiness_postgres_engine()
            health.get_readiness_redis_client()
            health.get_readiness_qdrant_client()

        create_engine.assert_called_once_with(
            settings.database_url,
            poolclass=NullPool,
            connect_args={
                "connect_timeout": settings.health_check_timeout_seconds,
            },
        )
        redis_from_url.assert_called_once_with(
            settings.redis_url,
            socket_connect_timeout=settings.health_check_timeout_seconds,
            socket_timeout=settings.health_check_timeout_seconds,
        )
        qdrant_client.assert_called_once_with(
            url=settings.qdrant_url,
            api_key=settings.qdrant_api_key or None,
            timeout=settings.health_check_timeout_seconds,
        )


class ReadinessEndpointTests(unittest.TestCase):
    def setUp(self):
        app = FastAPI()
        app.include_router(health.router)
        self.client = TestClient(app)

    def test_ready_response(self):
        checks = {
            "postgresql": "ready",
            "redis": "ready",
            "qdrant": "ready",
        }
        with patch("app.core.health.run_readiness_checks", return_value=checks):
            response = self.client.get("/ready")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.headers["cache-control"], "no-store")
        self.assertEqual(response.json(), {"status": "ready", "checks": checks})

    def test_not_ready_response_is_sanitized(self):
        checks = {
            "postgresql": "ready",
            "redis": "unavailable",
            "qdrant": "ready",
        }
        with patch("app.core.health.run_readiness_checks", return_value=checks):
            response = self.client.get("/ready")
        self.assertEqual(response.status_code, 503)
        self.assertEqual(
            response.json(),
            {"status": "not_ready", "checks": checks},
        )
        self.assertNotIn("url", response.text.lower())
        self.assertNotIn("credential", response.text.lower())


if __name__ == "__main__":
    unittest.main()

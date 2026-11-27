import unittest

from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.core.config import Settings
from app.core.security import configure_security_middleware


class SecurityMiddlewareTests(unittest.TestCase):
    def setUp(self):
        settings = Settings(
            _env_file=None,
            app_name="HireFlow",
            database_url="postgresql+psycopg://test:test@localhost/test",
            redis_url="redis://localhost:6379/0",
            qdrant_url="http://localhost:6333",
            jwt_secret="local-test-secret",
            frontend_origins=["https://app.example.com"],
            trusted_hosts=["api.example.com", "testserver"],
        )
        app = FastAPI()
        configure_security_middleware(app, settings)

        @app.get("/probe")
        def probe():
            return {"status": "ok"}

        self.client = TestClient(app)

    def test_allowed_origin_receives_exact_cors_headers(self):
        response = self.client.options(
            "/probe",
            headers={
                "Host": "api.example.com",
                "Origin": "https://app.example.com",
                "Access-Control-Request-Method": "GET",
                "Access-Control-Request-Headers": "Authorization",
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.headers["access-control-allow-origin"],
            "https://app.example.com",
        )
        self.assertNotIn("access-control-allow-credentials", response.headers)

    def test_unconfigured_origin_receives_no_allow_origin_header(self):
        response = self.client.get(
            "/probe",
            headers={
                "Host": "api.example.com",
                "Origin": "https://attacker.example",
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertNotIn("access-control-allow-origin", response.headers)

    def test_untrusted_host_is_rejected(self):
        response = self.client.get("/probe", headers={"Host": "attacker.example"})
        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.text, "Invalid host header")

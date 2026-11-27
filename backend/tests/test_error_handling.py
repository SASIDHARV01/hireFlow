import unittest
from unittest.mock import patch

from fastapi import FastAPI, HTTPException
from fastapi.testclient import TestClient

from app.core.config import settings
from app.core.errors import configure_error_handling


def build_app(*, debug: bool = False) -> FastAPI:
    app = FastAPI(debug=debug)
    configure_error_handling(app)

    @app.get("/http-error")
    def http_error():
        raise HTTPException(
            status_code=409,
            detail="Conflict detail.",
            headers={"X-Test-Header": "preserved"},
        )

    @app.get("/validation/{number}")
    def validation(number: int):
        return {"number": number}

    @app.post("/ok")
    def ok():
        return {"status": "ok"}

    @app.get("/boom")
    def boom():
        raise RuntimeError("sensitive-exception-marker")

    return app


class ErrorHandlingTests(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(
            build_app(),
            raise_server_exceptions=False,
        )

    def test_http_exception_preserves_contract_and_headers(self):
        response = self.client.get(
            "/http-error",
            headers={"X-Request-ID": "request-123"},
        )
        self.assertEqual(response.status_code, 409)
        self.assertEqual(response.headers["x-test-header"], "preserved")
        self.assertEqual(response.headers["x-request-id"], "request-123")
        self.assertEqual(
            response.json(),
            {"detail": "Conflict detail.", "request_id": "request-123"},
        )

    def test_framework_404_uses_consistent_error_contract(self):
        response = self.client.get("/missing")
        payload = response.json()
        self.assertEqual(response.status_code, 404)
        self.assertEqual(payload["detail"], "Not Found")
        self.assertEqual(response.headers["x-request-id"], payload["request_id"])

    def test_validation_errors_exclude_rejected_input(self):
        response = self.client.get("/validation/private-input")
        self.assertEqual(response.status_code, 422)
        payload = response.json()
        self.assertEqual(response.headers["x-request-id"], payload["request_id"])
        self.assertEqual(
            set(payload["detail"][0]),
            {"type", "loc", "msg"},
        )
        self.assertNotIn("private-input", response.text)
        self.assertNotIn("input", payload["detail"][0])
        self.assertNotIn("ctx", payload["detail"][0])

    def test_production_error_response_and_log_hide_exception_message(self):
        with patch.object(settings, "debug", False), patch(
            "app.core.errors.logger"
        ) as logger:
            response = self.client.get(
                "/boom?secret=query-secret",
                headers={"Authorization": "Bearer token-secret"},
            )
        self.assertEqual(response.status_code, 500)
        self.assertEqual(response.json()["detail"], "Internal server error.")
        self.assertNotIn("sensitive-exception-marker", response.text)
        self.assertNotIn("Traceback", response.text)
        logged = repr(logger.error.call_args)
        self.assertNotIn("sensitive-exception-marker", logged)
        self.assertNotIn("query-secret", logged)
        self.assertNotIn("token-secret", logged)
        self.assertFalse(logger.error.call_args.kwargs["exc_info"])

    def test_debug_mode_preserves_local_traceback(self):
        client = TestClient(
            build_app(debug=True),
            raise_server_exceptions=False,
        )
        with patch.object(settings, "debug", True):
            response = client.get("/boom")
        self.assertEqual(response.status_code, 500)
        self.assertIn("Traceback", response.text)
        self.assertIn("sensitive-exception-marker", response.text)

    def test_request_logging_excludes_sensitive_request_data(self):
        with patch("app.core.errors.logger") as logger:
            response = self.client.post(
                "/ok?secret=query-secret",
                json={"password": "body-secret"},
                headers={
                    "Authorization": "Bearer token-secret",
                    "X-Request-ID": "safe-request-id",
                },
            )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.headers["x-request-id"], "safe-request-id")
        logged = repr(logger.log.call_args)
        self.assertIn("'/ok'", logged)
        self.assertNotIn("query-secret", logged)
        self.assertNotIn("body-secret", logged)
        self.assertNotIn("token-secret", logged)

    def test_invalid_request_id_is_replaced(self):
        response = self.client.post(
            "/ok",
            headers={"X-Request-ID": "invalid request id\n"},
        )
        request_id = response.headers["x-request-id"]
        self.assertNotEqual(request_id, "invalid request id\n")
        self.assertEqual(len(request_id), 32)


if __name__ == "__main__":
    unittest.main()

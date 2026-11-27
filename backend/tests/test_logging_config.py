import json
import logging
from io import StringIO
import unittest

from app.core.logging_config import JsonFormatter


class JsonFormatterTests(unittest.TestCase):
    def test_formatter_emits_structured_json(self):
        stream = StringIO()
        handler = logging.StreamHandler(stream)
        handler.setFormatter(JsonFormatter())
        logger = logging.getLogger("test.hireflow.json")
        logger.handlers = [handler]
        logger.setLevel(logging.INFO)
        logger.propagate = False
        self.addCleanup(logger.handlers.clear)

        logger.info(
            "Request completed",
            extra={
                "event": "request_completed",
                "request_id": "request-123",
                "method": "GET",
                "path": "/health",
                "status_code": 200,
                "duration_ms": 1.25,
                "dependency": "postgresql",
            },
        )

        payload = json.loads(stream.getvalue())
        self.assertEqual(payload["level"], "INFO")
        self.assertEqual(payload["message"], "Request completed")
        self.assertEqual(payload["event"], "request_completed")
        self.assertEqual(payload["request_id"], "request-123")
        self.assertEqual(payload["method"], "GET")
        self.assertEqual(payload["path"], "/health")
        self.assertEqual(payload["status_code"], 200)
        self.assertEqual(payload["duration_ms"], 1.25)
        self.assertEqual(payload["dependency"], "postgresql")
        self.assertIn("timestamp", payload)
        self.assertNotIn("authorization", payload)
        self.assertNotIn("body", payload)


if __name__ == "__main__":
    unittest.main()

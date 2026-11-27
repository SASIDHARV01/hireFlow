"""Environment configuration tests; no live services or real credentials."""
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from pydantic import ValidationError

from app.core.config import Settings


class ConfigurationTests(unittest.TestCase):
    def setUp(self):
        self.environment = patch.dict(os.environ, {}, clear=True)
        self.environment.start()
        self.addCleanup(self.environment.stop)
        self.values = {
            "app_name": "HireFlow",
            "database_url": "postgresql+psycopg://test:test@localhost/test",
            "redis_url": "redis://localhost:6379/0",
            "qdrant_url": "http://localhost:6333",
            "jwt_secret": "local-test-secret",
        }

    def make_settings(self, **overrides):
        return Settings(_env_file=None, **(self.values | overrides))

    def production_settings(self, **overrides):
        production = {
            "app_env": "production",
            "jwt_secret": "x" * 32,
            "frontend_origins": ["https://app.hireflow.example"],
            "trusted_hosts": ["api.hireflow.example"],
        }
        return self.make_settings(**(production | overrides))

    def test_development_defaults_preserve_existing_settings(self):
        settings = self.make_settings()
        self.assertEqual(settings.app_env, "development")
        self.assertFalse(settings.debug)
        self.assertEqual(settings.log_level, "INFO")
        self.assertEqual(settings.access_token_expire_minutes, 30)
        self.assertEqual(settings.jwt_algorithm, "HS256")
        self.assertEqual(settings.QDRANT_URL, settings.qdrant_url)
        self.assertIsNone(settings.GEMINI_API_KEY)
        self.assertFalse(settings.auth_rate_limit_enabled)
        self.assertEqual(settings.health_check_timeout_seconds, 2)

    def test_environment_overrides_dotenv_and_qdrant_alias_matches(self):
        with TemporaryDirectory() as directory:
            env_file = Path(directory) / ".env"
            env_file.write_text("QDRANT_URL=http://file:6333\n")
            values = self.values.copy()
            values.pop("qdrant_url")
            with patch.dict(os.environ, {"QDRANT_URL": "http://environment:6333"}):
                settings = Settings(_env_file=env_file, **values)
            self.assertEqual(settings.qdrant_url, "http://environment:6333")
            self.assertEqual(settings.QDRANT_URL, settings.qdrant_url)

    def test_production_accepts_explicit_configuration(self):
        settings = self.production_settings()
        self.assertFalse(settings.debug)
        self.assertTrue(settings.auth_rate_limit_enabled)

    def test_production_rejects_debug_and_short_secret(self):
        for overrides in (
            {"debug": True, "jwt_secret": "x" * 32},
            {"jwt_secret": "short"},
        ):
            with self.subTest(overrides=overrides):
                with self.assertRaises(ValidationError):
                    self.production_settings(**overrides)

    def test_production_rejects_debug_log_level(self):
        with self.assertRaises(ValidationError):
            self.production_settings(log_level="DEBUG")

    def test_production_rejects_local_security_defaults(self):
        for override in (
            {"frontend_origins": ["http://localhost:3000", "http://127.0.0.1:3000"]},
            {"trusted_hosts": ["localhost", "127.0.0.1", "testserver"]},
        ):
            with self.subTest(override=override):
                with self.assertRaises(ValidationError):
                    self.production_settings(**override)

    def test_production_rejects_disabled_auth_rate_limit(self):
        with self.assertRaises(ValidationError):
            self.production_settings(auth_rate_limit_enabled=False)

    def test_production_environment_does_not_load_local_dotenv(self):
        with TemporaryDirectory() as directory:
            env_file = Path(directory) / ".env"
            env_file.write_text("JWT_SECRET=" + "x" * 32 + "\n")
            values = self.values.copy()
            values.pop("jwt_secret")
            with patch.dict(os.environ, {"APP_ENV": "production"}):
                with self.assertRaises(ValidationError):
                    Settings(_env_file=env_file, **values)

    def test_production_cannot_be_selected_only_in_local_dotenv(self):
        with TemporaryDirectory() as directory:
            env_file = Path(directory) / ".env"
            env_file.write_text("APP_ENV=production\n")
            with self.assertRaisesRegex(ValueError, "process environment"):
                Settings(_env_file=env_file, **self.values)

    def test_invalid_environment_and_token_lifetime_fail(self):
        for overrides in (
            {"app_env": "prodution"},
            {"access_token_expire_minutes": 0},
            {"auth_rate_limit_attempts": 0},
            {"auth_rate_limit_window_seconds": 0},
            {"health_check_timeout_seconds": 0},
            {"health_check_timeout_seconds": 11},
        ):
            with self.subTest(overrides=overrides):
                with self.assertRaises(ValidationError):
                    self.make_settings(**overrides)

    def test_security_lists_are_validated_and_deduplicated(self):
        settings = self.make_settings(
            frontend_origins=["https://app.example.com/", "https://app.example.com"],
            trusted_hosts=["API.EXAMPLE.COM", "api.example.com"],
        )
        self.assertEqual(settings.frontend_origins, ["https://app.example.com"])
        self.assertEqual(settings.trusted_hosts, ["api.example.com"])
        for override in (
            {"frontend_origins": ["*"]},
            {"frontend_origins": ["https://app.example.com/path"]},
            {"trusted_hosts": ["*"]},
            {"trusted_hosts": ["https://api.example.com"]},
        ):
            with self.subTest(override=override):
                with self.assertRaises(ValidationError):
                    self.make_settings(**override)

    def test_jwt_algorithm_is_restricted(self):
        with self.assertRaises(ValidationError):
            self.make_settings(jwt_algorithm="none")

    def test_validation_text_and_repr_do_not_include_credentials(self):
        secret = "sensitive-test-marker"
        with self.assertRaises(ValidationError) as error:
            self.make_settings(app_env="production", jwt_secret=secret)
        self.assertNotIn(secret, str(error.exception))
        self.assertNotIn(secret, repr(self.make_settings(jwt_secret=secret)))

    def test_dotenv_location_is_independent_of_working_directory(self):
        expected = Path(__file__).resolve().parents[1] / ".env"
        self.assertEqual(Settings.model_config["env_file"], expected)


if __name__ == "__main__":
    unittest.main()

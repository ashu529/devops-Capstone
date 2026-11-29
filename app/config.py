"""Application configuration for CampusFlow."""

import os
import secrets
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent


def _resolve_secret_key():
    """Return configured secret key, using a random ephemeral key in production if unset."""
    env_key = os.environ.get("CAMPUSFLOW_SECRET_KEY", "").strip()
    if env_key:
        return env_key
    app_env = os.environ.get("CAMPUSFLOW_ENV", "development").strip().lower()
    if app_env == "production":
        return secrets.token_hex(32)
    return "dev-campusflow-secret-key"


class Config:
    """Default configuration settings."""

    ENV = os.environ.get("CAMPUSFLOW_ENV", "development").strip().lower()
    DEBUG = False
    TESTING = False

    SECRET_KEY = _resolve_secret_key()
    SECRET_KEY_CONFIGURED = bool(os.environ.get("CAMPUSFLOW_SECRET_KEY", "").strip())

    APP_VERSION = os.environ.get("CAMPUSFLOW_VERSION", "1.0.0")
    DEPLOYMENT_COLOR = os.environ.get("CAMPUSFLOW_COLOR", "standard")

    DATABASE_PATH = os.environ.get(
        "CAMPUSFLOW_DB_PATH", str(BASE_DIR / "instance" / "campusflow.db")
    )
    LOG_DIR = os.environ.get("CAMPUSFLOW_LOG_DIR", str(BASE_DIR / "logs"))
    LOG_LEVEL = os.environ.get("CAMPUSFLOW_LOG_LEVEL", "INFO")

    # Baseline HTTP & cookie hardening
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    MAX_CONTENT_LENGTH = 1 * 1024 * 1024  # 1 MiB request cap

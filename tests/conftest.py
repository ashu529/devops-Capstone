"""Pytest fixtures for CampusFlow application tests."""

import pytest
from app import create_app


@pytest.fixture()
def app(tmp_path):
    """Create a Flask application configured with an isolated temporary SQLite DB."""
    db_file = tmp_path / "test_campusflow.db"
    application = create_app(
        {
            "TESTING": True,
            "DATABASE_PATH": str(db_file),
            "SECRET_KEY": "test-secret-key",
        }
    )
    yield application


@pytest.fixture()
def client(app):
    """Return a Flask test client."""
    return app.test_client()

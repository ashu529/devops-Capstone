"""Unit and integration tests for CampusFlow — full DevOps capstone suite."""

import json
from datetime import date, timedelta
from app.db import create_task, get_task_stats


def _iso_offset(days):
    """Return an ISO-8601 date string offset from today."""
    return (date.today() + timedelta(days=days)).isoformat()


# ---------------------------------------------------------------------------
# Health endpoint
# ---------------------------------------------------------------------------

def test_health_endpoint_returns_healthy(client):
    """GET /health should return 200 and healthy database status."""
    response = client.get("/health")
    assert response.status_code == 200
    payload = response.get_json()
    assert payload["status"] == "healthy"
    assert payload["service"] == "CampusFlow"
    assert payload["database"] == "connected"
    assert "timestamp" in payload
    assert "version" in payload
    assert "environment" in payload


def test_health_endpoint_content_type(client):
    """GET /health must return application/json."""
    response = client.get("/health")
    assert response.content_type.startswith("application/json")


# ---------------------------------------------------------------------------
# Metrics endpoint
# ---------------------------------------------------------------------------

def test_metrics_endpoint_structure(client):
    """GET /metrics should return 200 and expected metric keys."""
    response = client.get("/metrics")
    assert response.status_code == 200
    payload = response.get_json()
    assert payload["service"] == "CampusFlow"
    assert "uptime_seconds" in payload
    assert "requests_total" in payload
    assert isinstance(payload["requests_total"], int)
    assert "tasks" in payload
    task_stats = payload["tasks"]
    for key in ("total", "pending", "in_progress", "completed", "overdue"):
        assert key in task_stats


def test_metrics_counts_increase_after_creating_task(client):
    """Metrics total task count should increase after creating a task."""
    before = client.get("/metrics").get_json()["tasks"]["total"]
    client.post(
        "/tasks",
        data={
            "title": "Metrics Count Test Task",
            "description": "",
            "deadline": _iso_offset(2),
            "priority": "Low",
            "status": "Pending",
        },
    )
    after = client.get("/metrics").get_json()["tasks"]["total"]
    assert after == before + 1


# ---------------------------------------------------------------------------
# Dashboard and routing
# ---------------------------------------------------------------------------

def test_dashboard_loads_empty_state(client):
    """GET / should load successfully and show zero counts initially."""
    response = client.get("/")
    assert response.status_code == 200
    html = response.get_data(as_text=True)
    assert "Academic Task Overview" in html
    assert "No tasks found" in html


def test_security_headers_present(client):
    """HTTP responses should include baseline security headers."""
    response = client.get("/")
    assert response.headers.get("X-Content-Type-Options") == "nosniff"
    assert response.headers.get("X-Frame-Options") == "SAMEORIGIN"
    assert "Referrer-Policy" in response.headers


# ---------------------------------------------------------------------------
# CRUD lifecycle
# ---------------------------------------------------------------------------

def test_create_view_edit_and_delete_task(client):
    """Full CRUD lifecycle through the web routes."""
    due = _iso_offset(3)
    create_resp = client.post(
        "/tasks",
        data={
            "title": "DBMS Normalization Worksheet",
            "description": "Complete exercises 1 through 5",
            "deadline": due,
            "priority": "High",
            "status": "Pending",
        },
        follow_redirects=True,
    )
    assert create_resp.status_code == 200
    body = create_resp.get_data(as_text=True)
    assert "Task added successfully." in body
    assert "DBMS Normalization Worksheet" in body

    detail_resp = client.get("/tasks/1")
    assert detail_resp.status_code == 200
    assert "Complete exercises 1 through 5" in detail_resp.get_data(as_text=True)

    edit_page = client.get("/tasks/1/edit")
    assert edit_page.status_code == 200

    update_resp = client.post(
        "/tasks/1/edit",
        data={
            "title": "DBMS Normalization Worksheet (Final)",
            "description": "Updated notes",
            "deadline": due,
            "priority": "Medium",
            "status": "Completed",
        },
        follow_redirects=True,
    )
    assert update_resp.status_code == 200
    updated_body = update_resp.get_data(as_text=True)
    assert "Task updated successfully." in updated_body
    assert "DBMS Normalization Worksheet (Final)" in updated_body

    delete_resp = client.post("/tasks/1/delete", follow_redirects=True)
    assert delete_resp.status_code == 200
    deleted_body = delete_resp.get_data(as_text=True)
    assert "Task deleted." in deleted_body
    assert "DBMS Normalization Worksheet (Final)" not in deleted_body


def test_quick_status_update(client):
    """POST /tasks/<id>/status should update status cleanly."""
    client.post(
        "/tasks",
        data={
            "title": "Prepare DevOps Slides",
            "description": "",
            "deadline": _iso_offset(2),
            "priority": "Low",
            "status": "Pending",
        },
    )
    resp = client.post(
        "/tasks/1/status",
        data={"status": "Completed"},
        follow_redirects=True,
    )
    assert resp.status_code == 200
    body = resp.get_data(as_text=True)
    assert "Task marked as Completed." in body
    assert "cf-badge-status-completed" in body


def test_invalid_status_update_returns_400(client):
    """POST /tasks/<id>/status with an invalid status should return 400."""
    client.post(
        "/tasks",
        data={
            "title": "Invalid Status Test",
            "description": "",
            "deadline": _iso_offset(1),
            "priority": "Low",
            "status": "Pending",
        },
    )
    resp = client.post("/tasks/1/status", data={"status": "Done"})
    assert resp.status_code == 400


# ---------------------------------------------------------------------------
# Input validation
# ---------------------------------------------------------------------------

def test_validation_rejects_invalid_task_input(client):
    """Invalid task submissions should return 400 and report validation errors."""
    resp = client.post(
        "/tasks",
        data={
            "title": "   ",
            "description": "Bad submission",
            "deadline": "not-a-date",
            "priority": "Urgent",
            "status": "Unknown",
        },
    )
    assert resp.status_code == 400
    html = resp.get_data(as_text=True)
    assert "Task title is required." in html
    assert "Deadline must be a valid date in YYYY-MM-DD format." in html
    assert "Priority must be High, Medium, or Low." in html
    assert "Status must be Pending, In Progress, or Completed." in html


def test_title_too_long_rejected(client):
    """A title exceeding 120 characters should fail validation."""
    resp = client.post(
        "/tasks",
        data={
            "title": "A" * 121,
            "description": "",
            "deadline": _iso_offset(1),
            "priority": "Low",
            "status": "Pending",
        },
    )
    assert resp.status_code == 400
    assert "120 characters or fewer" in resp.get_data(as_text=True)


# ---------------------------------------------------------------------------
# 404 handling
# ---------------------------------------------------------------------------

def test_missing_task_returns_404(client):
    """Requesting or modifying a non-existent task ID should return 404."""
    assert client.get("/tasks/999").status_code == 404
    assert client.get("/tasks/999/edit").status_code == 404
    assert client.post("/tasks/999/delete").status_code == 404


def test_unknown_route_returns_404(client):
    """A completely unknown URL should return a 404 error page."""
    resp = client.get("/nonexistent-path")
    assert resp.status_code == 404


# ---------------------------------------------------------------------------
# Statistics and overdue logic
# ---------------------------------------------------------------------------

def test_task_statistics_and_overdue_logic(app):
    """Stats should accurately count total, pending, completed, and overdue tasks."""
    with app.app_context():
        create_task("Overdue Task", "", _iso_offset(-2), "High", "Pending")
        create_task("Active Task", "", _iso_offset(2), "Medium", "In Progress")
        create_task("Done Past Task", "", _iso_offset(-5), "Low", "Completed")
        create_task("Pending Future", "", _iso_offset(5), "Low", "Pending")

        stats = get_task_stats()
        assert stats["total"] == 4
        assert stats["pending"] == 2
        assert stats["in_progress"] == 1
        assert stats["completed"] == 1
        assert stats["overdue"] == 1


def test_completed_task_not_counted_as_overdue(app):
    """A Completed task with a past deadline should not be overdue."""
    with app.app_context():
        create_task("Old Done Task", "", _iso_offset(-10), "High", "Completed")
        stats = get_task_stats()
        assert stats["overdue"] == 0
        assert stats["completed"] == 1


# ---------------------------------------------------------------------------
# Filtering
# ---------------------------------------------------------------------------

def test_dashboard_filters_by_status_and_priority(app, client):
    """Status and priority query parameters should filter displayed tasks."""
    with app.app_context():
        create_task("High Pending Task", "Alpha", _iso_offset(1), "High", "Pending")
        create_task("Low Completed Task", "Beta", _iso_offset(1), "Low", "Completed")
        create_task("Overdue Medium Task", "Gamma", _iso_offset(-1), "Medium", "Pending")

    resp = client.get("/?status=Pending&priority=High")
    assert resp.status_code == 200
    html = resp.get_data(as_text=True)
    assert "High Pending Task" in html
    assert "Low Completed Task" not in html
    assert "Overdue Medium Task" not in html

    overdue_resp = client.get("/?status=Overdue")
    assert overdue_resp.status_code == 200
    overdue_html = overdue_resp.get_data(as_text=True)
    assert "Overdue Medium Task" in overdue_html
    assert "High Pending Task" not in overdue_html


def test_keyword_search_filters_tasks(client):
    """The q= search parameter should filter by title and description keywords."""
    client.post("/tasks", data={
        "title": "Linear Algebra Homework",
        "description": "Chapter 3 matrices",
        "deadline": _iso_offset(2), "priority": "High", "status": "Pending",
    })
    client.post("/tasks", data={
        "title": "Chemistry Lab Report",
        "description": "Titration experiment",
        "deadline": _iso_offset(2), "priority": "Medium", "status": "Pending",
    })

    resp = client.get("/?q=matrices")
    assert resp.status_code == 200
    html = resp.get_data(as_text=True)
    assert "Linear Algebra Homework" in html
    assert "Chemistry Lab Report" not in html


def test_invalid_filter_values_default_to_all(client):
    """Unknown filter values should not cause errors; they default to All."""
    resp = client.get("/?status=DoesNotExist&priority=SuperHigh")
    assert resp.status_code == 200


# ---------------------------------------------------------------------------
# Config validation
# ---------------------------------------------------------------------------

def test_config_has_security_cookie_settings(app):
    """Flask config should include session cookie security settings."""
    assert app.config.get("SESSION_COOKIE_HTTPONLY") is True
    assert app.config.get("SESSION_COOKIE_SAMESITE") == "Lax"


def test_config_max_content_length_set(app):
    """MAX_CONTENT_LENGTH should be set to protect against large request bodies."""
    assert app.config.get("MAX_CONTENT_LENGTH") is not None
    assert app.config["MAX_CONTENT_LENGTH"] <= 10 * 1024 * 1024

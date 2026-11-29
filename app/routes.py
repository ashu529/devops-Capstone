"""HTTP routes for the CampusFlow student task management application."""

from datetime import date, datetime, timezone
import time
from urllib.parse import urlparse
from flask import (
    Blueprint,
    abort,
    current_app,
    flash,
    jsonify,
    redirect,
    render_template,
    request,
    url_for,
)

from app.db import (
    check_db_health,
    create_task,
    delete_task,
    get_task_by_id,
    get_task_stats,
    list_tasks,
    update_task,
    update_task_status,
)
from app.validators import (
    VALID_PRIORITIES,
    VALID_STATUSES,
    validate_status_value,
    validate_task_input,
)

main_bp = Blueprint("main", __name__)

VALID_STATUS_FILTERS = ("All", "Pending", "In Progress", "Completed", "Overdue")
VALID_PRIORITY_FILTERS = ("All", "High", "Medium", "Low")


def _render_dashboard(form_data=None, form_errors=None, status_code=200):
    """Render the dashboard with active filters, task list, and summary stats."""
    raw_status = request.args.get("status", "All")
    raw_priority = request.args.get("priority", "All")
    search_query = (request.args.get("q") or "").strip()

    status_filter = raw_status if raw_status in VALID_STATUS_FILTERS else "All"
    priority_filter = (
        raw_priority if raw_priority in VALID_PRIORITY_FILTERS else "All"
    )

    today_iso = date.today().isoformat()
    stats = get_task_stats(today_iso=today_iso)
    tasks = list_tasks(
        status_filter=None if status_filter == "All" else status_filter,
        priority_filter=None if priority_filter == "All" else priority_filter,
        search_query=search_query or None,
        today_iso=today_iso,
    )

    default_form = {
        "title": "",
        "description": "",
        "deadline": today_iso,
        "priority": "Medium",
        "status": "Pending",
    }
    if form_data:
        default_form.update(form_data)

    return (
        render_template(
            "index.html",
            tasks=tasks,
            stats=stats,
            filters={
                "status": status_filter,
                "priority": priority_filter,
                "q": search_query,
            },
            form_data=default_form,
            form_errors=form_errors or [],
            valid_priorities=VALID_PRIORITIES,
            valid_statuses=VALID_STATUSES,
            status_filters=VALID_STATUS_FILTERS,
            priority_filters=VALID_PRIORITY_FILTERS,
            today_iso=today_iso,
        ),
        status_code,
    )


def _safe_next_url():
    """Return safe relative redirect target if present, else dashboard URL."""
    next_url = request.form.get("next") or ""
    if next_url:
        parsed = urlparse(next_url)
        if not parsed.scheme and not parsed.netloc and next_url.startswith("/"):
            return next_url
    return url_for("main.index")


@main_bp.route("/", methods=["GET"])
def index():
    """Display the student task dashboard with stats and optional filters."""
    return _render_dashboard()


@main_bp.route("/tasks", methods=["POST"])
def add_task():
    """Create a new task after validating form input."""
    cleaned, errors = validate_task_input(request.form)
    if errors:
        current_app.logger.warning("Task creation validation failed: %s", errors)
        return _render_dashboard(
            form_data=cleaned, form_errors=errors, status_code=400
        )

    task_id = create_task(
        title=cleaned["title"],
        description=cleaned["description"],
        deadline=cleaned["deadline"],
        priority=cleaned["priority"],
        status=cleaned["status"],
    )
    current_app.logger.info(
        "Created task id=%s title=%r priority=%s status=%s",
        task_id,
        cleaned["title"],
        cleaned["priority"],
        cleaned["status"],
    )
    flash("Task added successfully.", "success")
    return redirect(url_for("main.index"))


@main_bp.route("/tasks/<int:task_id>", methods=["GET"])
def view_task(task_id):
    """Display full details for a single task."""
    task = get_task_by_id(task_id)
    if task is None:
        abort(404, description="The requested task could not be found.")
    return render_template("task_detail.html", task=task)


@main_bp.route("/tasks/<int:task_id>/edit", methods=["GET", "POST"])
def edit_task(task_id):
    """Display and process the edit form for an existing task."""
    task = get_task_by_id(task_id)
    if task is None:
        abort(404, description="The requested task could not be found.")

    if request.method == "GET":
        return render_template(
            "edit_task.html",
            task=task,
            form_data=task,
            form_errors=[],
            valid_priorities=VALID_PRIORITIES,
            valid_statuses=VALID_STATUSES,
        )

    cleaned, errors = validate_task_input(request.form, default_status=task["status"])
    if errors:
        current_app.logger.warning(
            "Task update validation failed for id=%s: %s", task_id, errors
        )
        return (
            render_template(
                "edit_task.html",
                task=task,
                form_data=cleaned,
                form_errors=errors,
                valid_priorities=VALID_PRIORITIES,
                valid_statuses=VALID_STATUSES,
            ),
            400,
        )

    update_task(
        task_id=task_id,
        title=cleaned["title"],
        description=cleaned["description"],
        deadline=cleaned["deadline"],
        priority=cleaned["priority"],
        status=cleaned["status"],
    )
    current_app.logger.info("Updated task id=%s title=%r", task_id, cleaned["title"])
    flash("Task updated successfully.", "success")
    return redirect(url_for("main.index"))


@main_bp.route("/tasks/<int:task_id>/status", methods=["POST"])
def change_task_status(task_id):
    """Quickly update a task's status from the dashboard."""
    task = get_task_by_id(task_id)
    if task is None:
        abort(404, description="The requested task could not be found.")

    new_status = (request.form.get("status") or "").strip()
    if not validate_status_value(new_status):
        current_app.logger.warning(
            "Invalid status %r submitted for task id=%s", new_status, task_id
        )
        abort(400, description="Invalid task status specified.")

    update_task_status(task_id, new_status)
    current_app.logger.info(
        "Changed task id=%s status from %s to %s", task_id, task["status"], new_status
    )
    flash(f"Task marked as {new_status}.", "success")
    return redirect(_safe_next_url())


@main_bp.route("/tasks/<int:task_id>/delete", methods=["POST"])
def remove_task(task_id):
    """Delete an existing task."""
    deleted = delete_task(task_id)
    if not deleted:
        abort(404, description="The requested task could not be found.")

    current_app.logger.info("Deleted task id=%s", task_id)
    flash("Task deleted.", "info")
    return redirect(_safe_next_url())


@main_bp.route("/health", methods=["GET"])
def health():
    """Return application and SQLite database health status."""
    timestamp = datetime.now(timezone.utc).replace(microsecond=0).isoformat()
    meta = {
        "service": "CampusFlow",
        "version": current_app.config.get("APP_VERSION", "1.0.0"),
        "environment": current_app.config.get("ENV", "development"),
        "color": current_app.config.get("DEPLOYMENT_COLOR", "standard"),
        "timestamp": timestamp,
    }
    try:
        check_db_health()
        return (
            jsonify(
                {
                    "status": "healthy",
                    "database": "connected",
                    **meta,
                }
            ),
            200,
        )
    except Exception:
        current_app.logger.exception("Health check failed while querying SQLite.")
        return (
            jsonify(
                {
                    "status": "unhealthy",
                    "database": "error",
                    **meta,
                }
            ),
            503,
        )


@main_bp.route("/metrics", methods=["GET"])
def metrics():
    """Return lightweight operational and task metrics in JSON format."""
    timestamp = datetime.now(timezone.utc).replace(microsecond=0).isoformat()
    start_time = current_app.extensions.get("campusflow_start_time", time.monotonic())
    uptime_seconds = round(max(0.0, time.monotonic() - start_time), 2)
    requests_total = current_app.extensions.get("campusflow_requests_total", 0)
    stats = get_task_stats()

    return (
        jsonify(
            {
                "service": "CampusFlow",
                "version": current_app.config.get("APP_VERSION", "1.0.0"),
                "environment": current_app.config.get("ENV", "development"),
                "color": current_app.config.get("DEPLOYMENT_COLOR", "standard"),
                "uptime_seconds": uptime_seconds,
                "requests_total": requests_total,
                "tasks": stats,
                "timestamp": timestamp,
            }
        ),
        200,
    )

"""Input validation helpers for CampusFlow task data."""

from datetime import datetime

VALID_PRIORITIES = ("High", "Medium", "Low")
VALID_STATUSES = ("Pending", "In Progress", "Completed")
TITLE_MAX_LENGTH = 120
DESCRIPTION_MAX_LENGTH = 1000


def validate_task_input(form_data, default_status="Pending"):
    """Validate and normalize task fields from a form or mapping.

    Returns:
        tuple[dict, list[str]]: Normalized task payload and a list of error messages.
    """
    errors = []

    title = (form_data.get("title") or "").strip()
    description = (form_data.get("description") or "").strip()
    deadline = (form_data.get("deadline") or "").strip()
    priority = (form_data.get("priority") or "").strip()
    status = (form_data.get("status") or default_status).strip()

    if not title:
        errors.append("Task title is required.")
    elif len(title) > TITLE_MAX_LENGTH:
        errors.append(f"Task title must be {TITLE_MAX_LENGTH} characters or fewer.")

    if len(description) > DESCRIPTION_MAX_LENGTH:
        errors.append(
            f"Description must be {DESCRIPTION_MAX_LENGTH} characters or fewer."
        )

    if not deadline:
        errors.append("Deadline date is required.")
    else:
        try:
            datetime.strptime(deadline, "%Y-%m-%d")
        except ValueError:
            errors.append("Deadline must be a valid date in YYYY-MM-DD format.")

    if priority not in VALID_PRIORITIES:
        errors.append("Priority must be High, Medium, or Low.")

    if status not in VALID_STATUSES:
        errors.append("Status must be Pending, In Progress, or Completed.")

    cleaned = {
        "title": title,
        "description": description,
        "deadline": deadline,
        "priority": priority,
        "status": status,
    }
    return cleaned, errors


def validate_status_value(status):
    """Return True if the provided status string is a valid task status."""
    return (status or "").strip() in VALID_STATUSES

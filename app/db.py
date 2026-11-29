"""SQLite database helpers and task repository functions."""

import sqlite3
from datetime import date, datetime, timezone
from pathlib import Path
from flask import current_app, g

SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS tasks (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    description TEXT NOT NULL DEFAULT '',
    deadline TEXT NOT NULL,
    priority TEXT NOT NULL CHECK (priority IN ('High', 'Medium', 'Low')),
    status TEXT NOT NULL CHECK (status IN ('Pending', 'In Progress', 'Completed')),
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);
"""


def _utc_now_iso():
    """Return current UTC timestamp in ISO-8601 format without microseconds."""
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def _today_iso(today_iso=None):
    """Return provided ISO date string or today's local ISO date."""
    return today_iso or date.today().isoformat()


def get_db():
    """Return a request-scoped SQLite connection."""
    if "db" not in g:
        db_path = Path(current_app.config["DATABASE_PATH"])
        db_path.parent.mkdir(parents=True, exist_ok=True)
        conn = sqlite3.connect(db_path, detect_types=sqlite3.PARSE_DECLTYPES)
        conn.row_factory = sqlite3.Row
        g.db = conn
    return g.db


def close_db(exception=None):
    """Close the request-scoped SQLite connection if open."""
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db():
    """Initialize the database schema if it does not already exist."""
    db = get_db()
    db.executescript(SCHEMA_SQL)
    db.commit()


def check_db_health():
    """Verify SQLite database connectivity by running a lightweight query."""
    db = get_db()
    db.execute("SELECT 1").fetchone()
    return True


def _serialize_task(row, today):
    """Convert a sqlite3.Row into a template-friendly dictionary with overdue flags."""
    task = dict(row)
    task["is_overdue"] = task["status"] != "Completed" and task["deadline"] < today
    task["is_due_today"] = task["status"] != "Completed" and task["deadline"] == today
    return task


def get_task_stats(today_iso=None):
    """Compute overall counts for total, pending, in-progress, completed, and overdue tasks."""
    today = _today_iso(today_iso)
    db = get_db()
    row = db.execute(
        """
        SELECT
            COUNT(*) AS total,
            COALESCE(SUM(CASE WHEN status = 'Pending' THEN 1 ELSE 0 END), 0) AS pending,
            COALESCE(SUM(CASE WHEN status = 'In Progress' THEN 1 ELSE 0 END), 0) AS in_progress,
            COALESCE(SUM(CASE WHEN status = 'Completed' THEN 1 ELSE 0 END), 0) AS completed,
            COALESCE(SUM(CASE WHEN status != 'Completed' AND deadline < ? THEN 1 ELSE 0 END), 0) AS overdue
        FROM tasks
        """,
        (today,),
    ).fetchone()
    return {
        "total": row["total"],
        "pending": row["pending"],
        "in_progress": row["in_progress"],
        "completed": row["completed"],
        "overdue": row["overdue"],
    }


def list_tasks(
    status_filter=None, priority_filter=None, search_query=None, today_iso=None
):
    """Fetch tasks matching optional status, priority, and keyword filters."""
    today = _today_iso(today_iso)
    db = get_db()

    clauses = []
    params = []

    if status_filter == "Overdue":
        clauses.append("status != 'Completed' AND deadline < ?")
        params.append(today)
    elif status_filter in ("Pending", "In Progress", "Completed"):
        clauses.append("status = ?")
        params.append(status_filter)

    if priority_filter in ("High", "Medium", "Low"):
        clauses.append("priority = ?")
        params.append(priority_filter)

    if search_query:
        pattern = f"%{search_query.strip()}%"
        clauses.append("(title LIKE ? OR description LIKE ?)")
        params.extend([pattern, pattern])

    where_sql = f"WHERE {' AND '.join(clauses)}" if clauses else ""
    query = f"""
        SELECT id, title, description, deadline, priority, status, created_at, updated_at
        FROM tasks
        {where_sql}
        ORDER BY
            CASE WHEN status = 'Completed' THEN 1 ELSE 0 END ASC,
            deadline ASC,
            CASE priority
                WHEN 'High' THEN 1
                WHEN 'Medium' THEN 2
                ELSE 3
            END ASC,
            id DESC
    """
    rows = db.execute(query, params).fetchall()
    return [_serialize_task(row, today) for row in rows]


def get_task_by_id(task_id, today_iso=None):
    """Fetch a single task by ID, or None if not found."""
    today = _today_iso(today_iso)
    db = get_db()
    row = db.execute(
        """
        SELECT id, title, description, deadline, priority, status, created_at, updated_at
        FROM tasks
        WHERE id = ?
        """,
        (task_id,),
    ).fetchone()
    return _serialize_task(row, today) if row else None


def create_task(title, description, deadline, priority, status):
    """Insert a new task and return its generated row ID."""
    now = _utc_now_iso()
    db = get_db()
    cursor = db.execute(
        """
        INSERT INTO tasks (title, description, deadline, priority, status, created_at, updated_at)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        (title, description, deadline, priority, status, now, now),
    )
    db.commit()
    return cursor.lastrowid


def update_task(task_id, title, description, deadline, priority, status):
    """Update an existing task. Returns True if a row was updated."""
    now = _utc_now_iso()
    db = get_db()
    cursor = db.execute(
        """
        UPDATE tasks
        SET title = ?, description = ?, deadline = ?, priority = ?, status = ?, updated_at = ?
        WHERE id = ?
        """,
        (title, description, deadline, priority, status, now, task_id),
    )
    db.commit()
    return cursor.rowcount > 0


def update_task_status(task_id, status):
    """Update only the status of an existing task. Returns True if updated."""
    now = _utc_now_iso()
    db = get_db()
    cursor = db.execute(
        """
        UPDATE tasks
        SET status = ?, updated_at = ?
        WHERE id = ?
        """,
        (status, now, task_id),
    )
    db.commit()
    return cursor.rowcount > 0


def delete_task(task_id):
    """Delete a task by ID. Returns True if a row was deleted."""
    db = get_db()
    cursor = db.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
    db.commit()
    return cursor.rowcount > 0

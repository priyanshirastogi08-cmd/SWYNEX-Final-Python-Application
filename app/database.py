import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


class DatabaseError(Exception):
    """Raised when SQLite operations fail."""


SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS tracker_items (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    item_type TEXT NOT NULL DEFAULT 'task',
    priority TEXT NOT NULL DEFAULT 'medium',
    status TEXT NOT NULL DEFAULT 'pending',
    streak INTEGER NOT NULL DEFAULT 0,
    notes TEXT,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);
"""


def _utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def init_db(db_path: Path) -> None:
    try:
        db_path.parent.mkdir(parents=True, exist_ok=True)
        with sqlite3.connect(db_path) as conn:
            conn.execute(SCHEMA_SQL)
            conn.commit()
    except sqlite3.Error as exc:
        raise DatabaseError(f"Failed to initialize database: {exc}") from exc


def create_item(db_path: Path, payload: dict[str, Any]) -> dict[str, Any]:
    now = _utc_now()
    sql = """
    INSERT INTO tracker_items (
        title, item_type, priority, status, streak, notes, created_at, updated_at
    ) VALUES (?, ?, ?, 'pending', 0, ?, ?, ?);
    """
    try:
        with sqlite3.connect(db_path) as conn:
            conn.row_factory = sqlite3.Row
            cur = conn.execute(
                sql,
                (
                    payload["title"],
                    payload["item_type"].value if hasattr(payload["item_type"], "value") else payload["item_type"],
                    payload["priority"].value if hasattr(payload["priority"], "value") else payload["priority"],
                    payload.get("notes"),
                    now,
                    now,
                ),
            )
            conn.commit()
            row = conn.execute(
                "SELECT * FROM tracker_items WHERE id = ?;", (cur.lastrowid,)
            ).fetchone()
            return dict(row)
    except sqlite3.Error as exc:
        raise DatabaseError(f"Failed to create item: {exc}") from exc


def list_items(
    db_path: Path,
    status: str | None = None,
    priority: str | None = None,
    item_type: str | None = None,
) -> list[dict[str, Any]]:
    clauses: list[str] = []
    params: list[Any] = []

    if status:
        clauses.append("status = ?")
        params.append(status)
    if priority:
        clauses.append("priority = ?")
        params.append(priority)
    if item_type:
        clauses.append("item_type = ?")
        params.append(item_type)

    where_sql = f"WHERE {' AND '.join(clauses)}" if clauses else ""
    sql = f"SELECT * FROM tracker_items {where_sql} ORDER BY id DESC;"

    try:
        with sqlite3.connect(db_path) as conn:
            conn.row_factory = sqlite3.Row
            rows = conn.execute(sql, params).fetchall()
            return [dict(r) for r in rows]
    except sqlite3.Error as exc:
        raise DatabaseError(f"Failed to list items: {exc}") from exc


def get_item(db_path: Path, item_id: int) -> dict[str, Any] | None:
    try:
        with sqlite3.connect(db_path) as conn:
            conn.row_factory = sqlite3.Row
            row = conn.execute("SELECT * FROM tracker_items WHERE id = ?;", (item_id,)).fetchone()
            return dict(row) if row else None
    except sqlite3.Error as exc:
        raise DatabaseError(f"Failed to fetch item {item_id}: {exc}") from exc


def update_item(db_path: Path, item_id: int, updates: dict[str, Any]) -> dict[str, Any] | None:
    existing = get_item(db_path, item_id)
    if not existing:
        return None

    fields: list[str] = []
    params: list[Any] = []

    for key in ("title", "priority", "status", "notes"):
        if key in updates and updates[key] is not None:
            val = updates[key].value if hasattr(updates[key], "value") else updates[key]
            fields.append(f"{key} = ?")
            params.append(val)

    # Increment streak when a habit is marked completed
    new_status = updates.get("status")
    status_val = new_status.value if hasattr(new_status, "value") else new_status
    if existing["item_type"] == "habit" and status_val == "completed" and existing["status"] != "completed":
        fields.append("streak = ?")
        params.append(existing["streak"] + 1)

    if not fields:
        return existing

    fields.append("updated_at = ?")
    params.append(_utc_now())
    params.append(item_id)

    sql = f"UPDATE tracker_items SET {', '.join(fields)} WHERE id = ?;"
    try:
        with sqlite3.connect(db_path) as conn:
            conn.execute(sql, params)
            conn.commit()
        return get_item(db_path, item_id)
    except sqlite3.Error as exc:
        raise DatabaseError(f"Failed to update item {item_id}: {exc}") from exc


def delete_item(db_path: Path, item_id: int) -> bool:
    try:
        with sqlite3.connect(db_path) as conn:
            cur = conn.execute("DELETE FROM tracker_items WHERE id = ?;", (item_id,))
            conn.commit()
            return cur.rowcount > 0
    except sqlite3.Error as exc:
        raise DatabaseError(f"Failed to delete item {item_id}: {exc}") from exc
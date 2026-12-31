"""SQLite storage for endpoint check history."""

import os
import sqlite3
from pathlib import Path

import pandas as pd

DEFAULT_DB_PATH = Path.home() / ".cache" / "cloud_service_health_monitor" / "history.db"
DB_PATH = Path(os.getenv("MONITOR_DB_PATH", str(DEFAULT_DB_PATH)))


def init_db() -> None:
    """Create the database folder, table and lookup index when needed."""
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(DB_PATH, timeout=10) as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS health_checks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                checked_at TEXT NOT NULL,
                endpoint_name TEXT NOT NULL,
                url TEXT NOT NULL,
                http_status INTEGER,
                response_time_ms REAL,
                status TEXT NOT NULL,
                error TEXT
            )
            """
        )
        connection.execute(
            "CREATE INDEX IF NOT EXISTS idx_health_checks_checked_at "
            "ON health_checks (checked_at)"
        )


def save_check(result: dict) -> None:
    """Insert one endpoint result into the history table."""
    with sqlite3.connect(DB_PATH, timeout=10) as connection:
        connection.execute(
            """
            INSERT INTO health_checks
            (checked_at, endpoint_name, url, http_status, response_time_ms, status, error)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                result["checked_at"],
                result["endpoint_name"],
                result["url"],
                result["http_status"],
                result["response_time_ms"],
                result["status"],
                result["error"],
            ),
        )


def load_history(limit: int = 1000) -> pd.DataFrame:
    """Return the newest monitoring records as a DataFrame."""
    safe_limit = max(1, min(int(limit), 10000))
    with sqlite3.connect(DB_PATH, timeout=10) as connection:
        return pd.read_sql_query(
            """
            SELECT checked_at, endpoint_name, url, http_status,
                   response_time_ms, status, error
            FROM health_checks
            ORDER BY checked_at DESC, id DESC
            LIMIT ?
            """,
            connection,
            params=(safe_limit,),
        )

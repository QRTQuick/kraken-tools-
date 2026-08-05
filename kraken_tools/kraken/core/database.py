"""
SQLite persistence layer.

Stores Kraken's own state, independent of the system package manager:

    * ``installations`` – every tool installation attempt (audit trail).
    * ``settings``      – key/value settings (also mirrored to JSON).
    * ``activity_log``  – high-level user actions shown in the Logs page.

Threading note: SQLite is used with ``check_same_thread=False`` and each
operation acquires a lock, since background installer threads write while
the GUI reads.
"""

from __future__ import annotations

import json
import sqlite3
import threading
import time
from pathlib import Path

from kraken.config import DB_PATH, ensure_dirs
from kraken.core.logger import get_logger

log = get_logger("database")

_SCHEMA = """
CREATE TABLE IF NOT EXISTS installations (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    plugin_id TEXT NOT NULL,
    tool_name TEXT NOT NULL,
    action TEXT NOT NULL,              -- install | remove | update
    command TEXT,
    status TEXT NOT NULL,              -- running | ok | failed
    exit_code INTEGER,
    started_at REAL,
    finished_at REAL,
    detail TEXT
);
CREATE TABLE IF NOT EXISTS settings (
    key TEXT PRIMARY KEY,
    value TEXT
);
CREATE TABLE IF NOT EXISTS activity_log (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    ts REAL NOT NULL,
    level TEXT NOT NULL,
    message TEXT NOT NULL
);
"""


class Database:
    """Thread-safe wrapper around the SQLite database."""

    def __init__(self, path: Path = DB_PATH):
        ensure_dirs()
        self._path = path
        self._lock = threading.RLock()
        self._conn = sqlite3.connect(str(path), check_same_thread=False)
        self._conn.row_factory = sqlite3.Row
        with self._lock:
            self._conn.executescript(_SCHEMA)
            self._conn.commit()

    def close(self) -> None:
        with self._lock:
            self._conn.close()

    # ---- installations ---------------------------------------------------
    def log_installation(self, plugin_id, tool_name, action, command, status,
                         exit_code=None, detail=None) -> int:
        with self._lock:
            cur = self._conn.execute(
                """INSERT INTO installations
                   (plugin_id, tool_name, action, command, status, exit_code,
                    started_at, finished_at, detail)
                   VALUES (?,?,?,?,?,?,?,?,?)""",
                (plugin_id, tool_name, action, command, status, exit_code,
                 time.time(), None, detail),
            )
            self._conn.commit()
            return int(cur.lastrowid)

    def update_installation(self, row_id, status, exit_code=None, detail=None):
        with self._lock:
            self._conn.execute(
                """UPDATE installations
                   SET status=?, exit_code=?, finished_at=?, detail=?
                   WHERE id=?""",
                (status, exit_code, time.time(), detail, row_id),
            )
            self._conn.commit()

    def installations(self, limit=500):
        with self._lock:
            rows = self._conn.execute(
                "SELECT * FROM installations ORDER BY id DESC LIMIT ?", (limit,)
            ).fetchall()
        return [dict(r) for r in rows]

    # ---- settings --------------------------------------------------------
    def set_setting(self, key, value):
        with self._lock:
            self._conn.execute(
                "INSERT INTO settings(key,value) VALUES(?,?) "
                "ON CONFLICT(key) DO UPDATE SET value=excluded.value",
                (key, json.dumps(value)),
            )
            self._conn.commit()

    def get_setting(self, key, default=None):
        with self._lock:
            row = self._conn.execute(
                "SELECT value FROM settings WHERE key=?", (key,)
            ).fetchone()
        if row is None:
            return default
        try:
            return json.loads(row["value"])
        except (json.JSONDecodeError, TypeError):
            return row["value"]

    def all_settings(self):
        with self._lock:
            rows = self._conn.execute("SELECT key, value FROM settings").fetchall()
        out = {}
        for r in rows:
            try:
                out[r["key"]] = json.loads(r["value"])
            except (json.JSONDecodeError, TypeError):
                out[r["key"]] = r["value"]
        return out

    # ---- activity log ----------------------------------------------------
    def add_activity(self, level, message):
        with self._lock:
            self._conn.execute(
                "INSERT INTO activity_log(ts, level, message) VALUES(?,?,?)",
                (time.time(), level, message),
            )
            self._conn.commit()

    def activity(self, limit=500):
        with self._lock:
            rows = self._conn.execute(
                "SELECT * FROM activity_log ORDER BY id DESC LIMIT ?", (limit,)
            ).fetchall()
        return [dict(r) for r in rows]


# Singleton shared across the application.
DB = Database()

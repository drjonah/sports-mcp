"""Setup the database for the sports cache."""

import logging
import sqlite3

from sports_mcp.constants import DB_FILE

logger = logging.getLogger(__name__)

SCHEMA = """
CREATE TABLE IF NOT EXISTS stats_cache (
    key TEXT PRIMARY KEY,
    payload TEXT NOT NULL CHECK(json_valid(payload)),
    fetched_at TEXT NOT NULL,
    expires_at TEXT
);
"""


def connect_to_database() -> sqlite3.Connection:
    """Open a new SQLite connection with the cache's standard pragmas."""
    connection = sqlite3.connect(DB_FILE, check_same_thread=False)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA journal_mode = WAL")
    connection.execute("PRAGMA busy_timeout = 5000")
    return connection


def setup_database() -> None:
    """Create the cache schema if it does not already exist."""
    connection = connect_to_database()
    try:
        with connection:
            connection.executescript(SCHEMA)
    finally:
        connection.close()
    logger.info("database ready")


_connection: sqlite3.Connection | None = None


def get_connection() -> sqlite3.Connection:
    """Return a lazily-created, process-wide database connection.

    The connection is shared by the MCP tools so they can read from and
    write to the ``stats_cache`` table without reopening the database on
    every call. WAL mode plus ``busy_timeout`` (set in
    :func:`connect_to_database`) make the shared connection safe for the
    server's concurrent tool invocations.

    Returns:
        The shared :class:`sqlite3.Connection`.
    """
    global _connection
    if _connection is None:
        _connection = connect_to_database()
        logger.debug("opened shared database connection")
    return _connection

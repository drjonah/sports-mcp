"""Read/write helpers for the stats_cache table."""

import json
import logging
import sqlite3
from datetime import UTC, datetime, timedelta
from typing import Any

logger = logging.getLogger(__name__)


def get_cached(connection: sqlite3.Connection, key: str) -> dict[str, Any] | None:
    """Return a cached payload if present and not expired, else None."""
    row = connection.execute(
        """
        SELECT payload FROM stats_cache
        WHERE key = ?
          AND (expires_at IS NULL OR expires_at > ?)
        """,
        (key, datetime.now(UTC).isoformat()),
    ).fetchone()
    if row:
        logger.debug("cache hit: %s", key)
        return json.loads(row["payload"])
    logger.debug("cache miss: %s", key)
    return None


def set_cached(
    connection: sqlite3.Connection,
    key: str,
    payload: dict[str, Any],
    ttl: timedelta | None = None,
) -> None:
    """Insert or refresh a cached payload, keyed by ``key``."""
    now = datetime.now(UTC)
    expires_at = (now + ttl).isoformat() if ttl is not None else None
    logger.debug("cache write: %s ttl=%s", key, ttl)
    with connection:
        connection.execute(
            """
            INSERT INTO stats_cache (key, payload, fetched_at, expires_at)
            VALUES (?, ?, ?, ?)
            ON CONFLICT (key)
            DO UPDATE SET
                payload = excluded.payload,
                fetched_at = excluded.fetched_at,
                expires_at = excluded.expires_at
            """,
            (key, json.dumps(payload), now.isoformat(), expires_at),
        )

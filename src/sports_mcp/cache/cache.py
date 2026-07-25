"""Read/write helpers for the stats cache."""

import logging
from datetime import timedelta
from typing import Any

from sports_mcp.cache.store import get_store

logger = logging.getLogger(__name__)


async def get_cached(key: str, *, collection: str) -> dict[str, Any] | None:
    """Return a cached payload if present and not expired, else None.

    Args:
        key: Opaque key identifying the payload within its collection.
        collection: Namespace for the key, e.g. the data source.

    Returns:
        The cached payload, or None on a miss.
    """
    payload = await get_store().get(key, collection=collection)
    if payload is not None:
        logger.debug("cache hit: %s/%s", collection, key)
        return payload
    logger.debug("cache miss: %s/%s", collection, key)
    return None


async def set_cached(
    key: str,
    payload: dict[str, Any],
    *,
    collection: str,
    ttl: timedelta,
) -> None:
    """Insert or refresh a cached payload, keyed by ``key``.

    Payloads larger than the store's size cap are silently dropped, so a
    write is not a guarantee that the next read will hit.

    Args:
        key: Opaque key identifying the payload within its collection.
        payload: The JSON-compatible payload to cache.
        collection: Namespace for the key, e.g. the data source.
        ttl: How long the payload stays valid.
    """
    logger.debug("cache write: %s/%s ttl=%s", collection, key, ttl)
    await get_store().put(
        key,
        payload,
        collection=collection,
        ttl=ttl.total_seconds(),
    )

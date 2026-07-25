"""The key-value store backing the stats cache."""

import logging

from key_value.aio.protocols.key_value import AsyncKeyValue
from key_value.aio.stores.memory import MemoryStore
from key_value.aio.wrappers.limit_size import LimitSizeWrapper

logger = logging.getLogger(__name__)

# The cache lives in the server process, so it has to stay bounded on both
# axes: entry count and entry size. A deploy host gives us ~1 GB of memory,
# and these caps keep the worst case well inside that.
MAX_ENTRIES_PER_COLLECTION = 256
MAX_ITEM_BYTES = 512 * 1024

_store: AsyncKeyValue | None = None


def get_store() -> AsyncKeyValue:
    """Return a lazily-created, process-wide cache store.

    The store is shared by the MCP tools so they can read and write cached
    payloads without rebuilding it on every call. Entries expire on their
    TTL, the least recently used are evicted past
    :data:`MAX_ENTRIES_PER_COLLECTION`, and payloads over
    :data:`MAX_ITEM_BYTES` are passed through uncached rather than stored.

    Returns:
        The shared :class:`AsyncKeyValue` store.
    """
    global _store
    if _store is None:
        _store = LimitSizeWrapper(
            key_value=MemoryStore(
                max_entries_per_collection=MAX_ENTRIES_PER_COLLECTION
            ),
            max_size=MAX_ITEM_BYTES,
            raise_on_too_large=False,
        )
        logger.debug("opened in-memory cache store")
    return _store


def reset_store() -> None:
    """Discard the cached data so the next :func:`get_store` starts empty."""
    global _store
    _store = None

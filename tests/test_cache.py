"""Tests for the in-memory stats cache."""

import asyncio
from collections.abc import Iterator
from datetime import timedelta

import pytest

from sports_mcp.cache.cache import get_cached, set_cached
from sports_mcp.cache.store import MAX_ITEM_BYTES, reset_store

COLLECTION = "test"
HOUR = timedelta(hours=1)


@pytest.fixture(autouse=True)
def memory_cache() -> Iterator[None]:
    """Give each test an empty cache so entries never leak between them."""
    reset_store()
    yield
    reset_store()


async def test_roundtrip() -> None:
    """A stored payload comes back unchanged."""
    await set_cached("key", {"value": 1}, collection=COLLECTION, ttl=HOUR)

    assert await get_cached("key", collection=COLLECTION) == {"value": 1}


async def test_miss_returns_none() -> None:
    """An unknown key is a miss rather than an error."""
    assert await get_cached("key", collection=COLLECTION) is None


async def test_expired_entry_is_a_miss() -> None:
    """A payload stops being served once its TTL runs out."""
    await set_cached(
        "key", {"value": 1}, collection=COLLECTION, ttl=timedelta(milliseconds=50)
    )
    await asyncio.sleep(0.1)

    assert await get_cached("key", collection=COLLECTION) is None


async def test_collections_are_isolated() -> None:
    """The same key in two collections refers to two different payloads."""
    await set_cached("key", {"value": 1}, collection="mlb", ttl=HOUR)

    assert await get_cached("key", collection="nba") is None


async def test_oversized_payload_is_not_stored() -> None:
    """Payloads past the size cap are dropped instead of eating memory."""
    payload = {"blob": "x" * (MAX_ITEM_BYTES + 1)}
    await set_cached("key", payload, collection=COLLECTION, ttl=HOUR)

    assert await get_cached("key", collection=COLLECTION) is None


async def test_reset_empties_the_cache() -> None:
    """reset_store discards everything the process had cached."""
    await set_cached("key", {"value": 1}, collection=COLLECTION, ttl=HOUR)
    reset_store()

    assert await get_cached("key", collection=COLLECTION) is None

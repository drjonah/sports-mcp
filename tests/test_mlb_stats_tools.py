"""Tests for MLB Stats API tools and their cache-first behavior."""

import sqlite3
from collections.abc import Iterator

import pytest

import sports_mcp.tools.mlb as mlb
from sports_mcp.database.setup import SCHEMA


class FakeMLBClient:
    """Stand-in for MLBClient that records calls instead of HTTP."""

    def __init__(self) -> None:
        self.calls: list[tuple] = []

    async def __aenter__(self) -> "FakeMLBClient":
        return self

    async def __aexit__(self, *exc: object) -> bool:
        return False

    async def list_teams(self) -> dict:
        self.calls.append(("list_teams",))
        return {"teams": [{"id": 133}]}

    async def get_team_stats(self, team_id: str, *, group: str, season: str) -> dict:
        self.calls.append(("get_team_stats", team_id, group, season))
        return {"stats": []}

    async def get_person(self, person_id: str) -> dict:
        self.calls.append(("get_person", person_id))
        return {"people": [{"id": 592450}]}

    async def get_person_stats(
        self, person_id: str, *, group: str, season: str
    ) -> dict:
        self.calls.append(("get_person_stats", person_id, group, season))
        return {"stats": []}

    async def get_venue(self, venue_id: str) -> dict:
        self.calls.append(("get_venue", venue_id))
        return {"venues": [{"id": 15}]}

    async def list_venues(self) -> dict:
        self.calls.append(("list_venues",))
        return {"venues": []}

    async def search_people(self, name: str) -> dict:
        self.calls.append(("search_people", name))
        return {"people": [{"id": 660271, "fullName": "Shohei Ohtani"}]}

    async def get_team_roster(self, team_id: str, *, season: str | None = None) -> dict:
        self.calls.append(("get_team_roster", team_id, season))
        return {"roster": [{"person": {"id": 660271}}]}

    async def get_person_game_log(
        self, person_id: str, *, group: str, season: str
    ) -> dict:
        self.calls.append(("get_person_game_log", person_id, group, season))
        return {"stats": [{"splits": []}]}


@pytest.fixture
def memory_db(monkeypatch: pytest.MonkeyPatch) -> Iterator[sqlite3.Connection]:
    """Point the MLB tools at a fresh in-memory cache database."""
    connection = sqlite3.connect(":memory:")
    connection.row_factory = sqlite3.Row
    connection.executescript(SCHEMA)
    monkeypatch.setattr(mlb, "get_connection", lambda: connection)
    yield connection
    connection.close()


@pytest.fixture
def fake_mlb_client(monkeypatch: pytest.MonkeyPatch) -> FakeMLBClient:
    """Replace MLBClient with a single shared FakeMLBClient."""
    client = FakeMLBClient()
    monkeypatch.setattr(mlb, "MLBClient", lambda *a, **k: client)
    return client


# -- get_mlb_team_stats -----------------------------------------------------


async def test_team_stats_hitting(
    memory_db: sqlite3.Connection, fake_mlb_client: FakeMLBClient
) -> None:
    """get_mlb_team_stats forwards team_id, group, and season."""
    result = await mlb.get_mlb_team_stats("133", "hitting", "2024")

    assert result == {"stats": []}
    assert fake_mlb_client.calls == [("get_team_stats", "133", "hitting", "2024")]


async def test_team_stats_cached(
    memory_db: sqlite3.Connection, fake_mlb_client: FakeMLBClient
) -> None:
    """Second identical call hits cache."""
    await mlb.get_mlb_team_stats("133", "hitting", "2024")
    await mlb.get_mlb_team_stats("133", "hitting", "2024")

    assert len(fake_mlb_client.calls) == 1


async def test_team_stats_different_groups_different_cache_keys(
    memory_db: sqlite3.Connection, fake_mlb_client: FakeMLBClient
) -> None:
    """Hitting and pitching use distinct cache keys."""
    await mlb.get_mlb_team_stats("133", "hitting", "2024")
    await mlb.get_mlb_team_stats("133", "pitching", "2024")

    assert len(fake_mlb_client.calls) == 2


async def test_team_stats_rejects_bad_group(
    memory_db: sqlite3.Connection, fake_mlb_client: FakeMLBClient
) -> None:
    """Invalid group raises ValueError before any fetch."""
    with pytest.raises(ValueError, match="group"):
        await mlb.get_mlb_team_stats("133", "fielding", "2024")

    assert fake_mlb_client.calls == []


# -- get_mlb_player_profile --------------------------------------------------


async def test_player_profile(
    memory_db: sqlite3.Connection, fake_mlb_client: FakeMLBClient
) -> None:
    """get_mlb_player_profile calls get_person."""
    result = await mlb.get_mlb_player_profile("592450")

    assert result == {"people": [{"id": 592450}]}
    assert fake_mlb_client.calls == [("get_person", "592450")]


async def test_player_profile_cached(
    memory_db: sqlite3.Connection, fake_mlb_client: FakeMLBClient
) -> None:
    """Second call served from cache."""
    await mlb.get_mlb_player_profile("592450")
    await mlb.get_mlb_player_profile("592450")

    assert len(fake_mlb_client.calls) == 1


# -- get_mlb_player_stats ----------------------------------------------------


async def test_player_stats_pitching(
    memory_db: sqlite3.Connection, fake_mlb_client: FakeMLBClient
) -> None:
    """get_mlb_player_stats forwards person_id, group, and season."""
    result = await mlb.get_mlb_player_stats("592450", "pitching", "2024")

    assert result == {"stats": []}
    assert fake_mlb_client.calls == [("get_person_stats", "592450", "pitching", "2024")]


async def test_player_stats_rejects_bad_group(
    memory_db: sqlite3.Connection, fake_mlb_client: FakeMLBClient
) -> None:
    """Invalid group raises ValueError before any fetch."""
    with pytest.raises(ValueError, match="group"):
        await mlb.get_mlb_player_stats("592450", "fielding", "2024")

    assert fake_mlb_client.calls == []


# -- get_mlb_venue -----------------------------------------------------------


async def test_venue(
    memory_db: sqlite3.Connection, fake_mlb_client: FakeMLBClient
) -> None:
    """get_mlb_venue calls get_venue."""
    result = await mlb.get_mlb_venue("15")

    assert result == {"venues": [{"id": 15}]}
    assert fake_mlb_client.calls == [("get_venue", "15")]


async def test_venue_cached(
    memory_db: sqlite3.Connection, fake_mlb_client: FakeMLBClient
) -> None:
    """Second call served from cache."""
    await mlb.get_mlb_venue("15")
    await mlb.get_mlb_venue("15")

    assert len(fake_mlb_client.calls) == 1


# -- list_mlb_venues ---------------------------------------------------------


async def test_list_venues(
    memory_db: sqlite3.Connection, fake_mlb_client: FakeMLBClient
) -> None:
    """list_mlb_venues calls list_venues."""
    result = await mlb.list_mlb_venues()

    assert result == {"venues": []}
    assert fake_mlb_client.calls == [("list_venues",)]


async def test_list_venues_cached(
    memory_db: sqlite3.Connection, fake_mlb_client: FakeMLBClient
) -> None:
    """Second call served from cache."""
    await mlb.list_mlb_venues()
    await mlb.list_mlb_venues()

    assert len(fake_mlb_client.calls) == 1

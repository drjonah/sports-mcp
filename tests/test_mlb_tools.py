"""Tests for the high-level MLB tools and their cache-first behavior."""

from collections.abc import Iterator
from datetime import date, timedelta
from typing import Any

import pytest
from key_value.aio.protocols.key_value import AsyncKeyValue

import sports_mcp.tools.mlb as mlb
from sports_mcp.cache.cache import set_cached
from sports_mcp.cache.store import get_store, reset_store
from sports_mcp.constants import SOURCE_MLB


class FakeMLBClient:
    """Stand-in for MLBClient that records calls instead of HTTP."""

    def __init__(self) -> None:
        self.calls: list[tuple] = []
        self.schedule_payload: dict = {"dates": []}
        self.game_log_payload: dict = {"stats": [{"splits": []}]}

    async def __aenter__(self) -> "FakeMLBClient":
        return self

    async def __aexit__(self, *exc: object) -> bool:
        return False

    async def get_schedule(self, **kwargs: Any) -> dict:
        self.calls.append(("get_schedule", kwargs))
        return self.schedule_payload

    async def get_standings(self, **kwargs: Any) -> dict:
        self.calls.append(("get_standings", kwargs))
        return {"records": []}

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
        return self.game_log_payload

    async def get_venue(self, venue_id: str) -> dict:
        self.calls.append(("get_venue", venue_id))
        return {"venues": [{"id": 15}]}

    async def list_venues(self) -> dict:
        self.calls.append(("list_venues",))
        return {"venues": []}


@pytest.fixture
def memory_cache() -> Iterator[AsyncKeyValue]:
    """Give each test an empty cache so entries never leak between them."""
    reset_store()
    yield get_store()
    reset_store()


def slate_key(date: str) -> str:
    """Return the cache key get_mlb_slate stores its payload under."""
    return mlb._cache_key(subject_type="slate", subject_id=date, stat_type="schedule")


@pytest.fixture
def fake_client(monkeypatch: pytest.MonkeyPatch) -> FakeMLBClient:
    """Replace MLBClient with a single shared FakeMLBClient."""
    client = FakeMLBClient()
    monkeypatch.setattr(mlb, "MLBClient", lambda *a, **k: client)
    return client


# -- get_mlb_slate -------------------------------------------------------------


async def test_slate_calls_schedule_with_date(
    memory_cache: AsyncKeyValue, fake_client: FakeMLBClient
) -> None:
    """get_mlb_slate calls get_schedule with the requested date."""
    target = (date.today() + timedelta(days=1)).isoformat()
    result = await mlb.get_mlb_slate(target)

    assert result == {"dates": []}
    assert len(fake_client.calls) == 1
    assert fake_client.calls[0][0] == "get_schedule"
    assert fake_client.calls[0][1]["date"] == target
    assert fake_client.calls[0][1]["hydrate"] == "probablePitcher"


async def test_slate_second_call_is_cached(
    memory_cache: AsyncKeyValue, fake_client: FakeMLBClient
) -> None:
    """A repeated slate request is served from cache without a new fetch."""
    target = (date.today() + timedelta(days=1)).isoformat()
    first = await mlb.get_mlb_slate(target)
    second = await mlb.get_mlb_slate(target)

    assert first == second
    assert len(fake_client.calls) == 1


async def test_slate_strips_copyright_before_caching(
    memory_cache: AsyncKeyValue, fake_client: FakeMLBClient
) -> None:
    """Fresh MLB payloads omit copyright metadata from output and storage."""
    fake_client.schedule_payload = {
        "copyright": "Copyright MLB Advanced Media",
        "dates": [],
    }
    target = (date.today() + timedelta(days=1)).isoformat()

    result = await mlb.get_mlb_slate(target)
    cached = await memory_cache.get(slate_key(target), collection=SOURCE_MLB)

    assert result == {"dates": []}
    assert cached == {"dates": []}


async def test_slate_strips_copyright_from_existing_cache(
    memory_cache: AsyncKeyValue, fake_client: FakeMLBClient
) -> None:
    """Previously cached copyright metadata is omitted from tool output."""
    target = (date.today() + timedelta(days=1)).isoformat()
    await mlb.get_mlb_slate(target)
    await set_cached(
        slate_key(target),
        {"copyright": "Copyright MLB", "dates": []},
        collection=SOURCE_MLB,
        ttl=mlb.SHORT_TTL,
    )

    result = await mlb.get_mlb_slate(target)

    assert result == {"dates": []}
    assert len(fake_client.calls) == 1


# -- get_mlb_standings ---------------------------------------------------------


async def test_standings_cached_and_params(
    memory_cache: AsyncKeyValue, fake_client: FakeMLBClient
) -> None:
    """Standings hit the API once and are cached thereafter."""
    await mlb.get_mlb_standings()
    await mlb.get_mlb_standings()

    assert len(fake_client.calls) == 1
    assert fake_client.calls[0][0] == "get_standings"


async def test_standings_with_season(
    memory_cache: AsyncKeyValue, fake_client: FakeMLBClient
) -> None:
    """Season param is forwarded to get_standings."""
    await mlb.get_mlb_standings("2024")

    assert fake_client.calls[0] == ("get_standings", {"season": "2024"})


# -- get_mlb_recent_results ----------------------------------------------------


async def test_recent_results_uses_date_range(
    memory_cache: AsyncKeyValue, fake_client: FakeMLBClient
) -> None:
    """get_mlb_recent_results calls get_schedule with a 3-day lookback."""
    result = await mlb.get_mlb_recent_results()

    assert result == {"dates": []}
    assert len(fake_client.calls) == 1
    call_name, kwargs = fake_client.calls[0]
    assert call_name == "get_schedule"
    assert "start_date" in kwargs
    assert "end_date" in kwargs
    assert kwargs["hydrate"] == "linescore"


async def test_recent_results_limits_games_across_dates(
    memory_cache: AsyncKeyValue, fake_client: FakeMLBClient
) -> None:
    """Recent results return only the requested number of latest games."""
    fake_client.schedule_payload = {
        "totalItems": 4,
        "dates": [
            {
                "date": "2025-07-01",
                "totalItems": 2,
                "games": [
                    {"id": 1, "status": {"abstractGameState": "Final"}},
                    {"id": 2, "status": {"abstractGameState": "Final"}},
                ],
            },
            {
                "date": "2025-07-02",
                "totalItems": 2,
                "games": [
                    {"id": 3, "status": {"abstractGameState": "Final"}},
                    {"id": 4, "status": {"abstractGameState": "Final"}},
                ],
            },
        ],
    }

    result = await mlb.get_mlb_recent_results(last_n=3)

    assert result["totalItems"] == 3
    assert [game["id"] for day in result["dates"] for game in day["games"]] == [
        2,
        3,
        4,
    ]


# -- get_mlb_team_schedule -----------------------------------------------------


async def test_team_schedule_next(
    memory_cache: AsyncKeyValue, fake_client: FakeMLBClient
) -> None:
    """The next schedule requests a future range and probable pitchers."""
    await mlb.get_mlb_team_schedule("133", "next")

    assert len(fake_client.calls) == 1
    call_name, kwargs = fake_client.calls[0]
    assert call_name == "get_schedule"
    assert kwargs["team_id"] == "133"
    assert "start_date" in kwargs
    assert "end_date" in kwargs
    assert kwargs["hydrate"] == "probablePitcher"


async def test_team_schedule_last(
    memory_cache: AsyncKeyValue, fake_client: FakeMLBClient
) -> None:
    """direction='last' calls get_schedule with team_id, past range, and linescore."""
    await mlb.get_mlb_team_schedule("133", "last")

    assert len(fake_client.calls) == 1
    call_name, kwargs = fake_client.calls[0]
    assert call_name == "get_schedule"
    assert kwargs["team_id"] == "133"
    assert kwargs["hydrate"] == "linescore"


async def test_team_schedule_last_respects_last_n(
    memory_cache: AsyncKeyValue, fake_client: FakeMLBClient
) -> None:
    """Historical team schedules return only the requested latest games."""
    fake_client.schedule_payload = {
        "dates": [
            {
                "date": "2025-07-01",
                "games": [
                    {"id": 1, "status": {"abstractGameState": "Final"}},
                    {"id": 2, "status": {"abstractGameState": "Final"}},
                    {"id": 3, "status": {"abstractGameState": "Final"}},
                ],
            }
        ]
    }

    result = await mlb.get_mlb_team_schedule("133", "last", last_n=2)

    assert [game["id"] for game in result["dates"][0]["games"]] == [2, 3]


async def test_team_schedule_directions_use_different_cache_keys(
    memory_cache: AsyncKeyValue, fake_client: FakeMLBClient
) -> None:
    """next/last map to distinct cache keys."""
    await mlb.get_mlb_team_schedule("133", "next")
    await mlb.get_mlb_team_schedule("133", "last")

    assert len(fake_client.calls) == 2


async def test_team_schedule_rejects_bad_direction(
    memory_cache: AsyncKeyValue, fake_client: FakeMLBClient
) -> None:
    """An unknown direction raises ValueError before any fetch."""
    with pytest.raises(ValueError, match="direction"):
        await mlb.get_mlb_team_schedule("133", "sideways")

    assert fake_client.calls == []


# -- list_mlb_teams ------------------------------------------------------------


async def test_list_teams(
    memory_cache: AsyncKeyValue, fake_client: FakeMLBClient
) -> None:
    """list_mlb_teams calls list_teams on the client."""
    result = await mlb.list_mlb_teams()

    assert result == {"teams": [{"id": 133}]}
    assert fake_client.calls == [("list_teams",)]


async def test_list_teams_cached(
    memory_cache: AsyncKeyValue, fake_client: FakeMLBClient
) -> None:
    """Second call served from cache."""
    await mlb.list_mlb_teams()
    await mlb.list_mlb_teams()

    assert len(fake_client.calls) == 1


# -- get_mlb_player_game_log ---------------------------------------------------


async def test_player_game_log_respects_last_n(
    memory_cache: AsyncKeyValue, fake_client: FakeMLBClient
) -> None:
    """Player game logs return only the requested latest splits."""
    fake_client.game_log_payload = {
        "stats": [{"splits": [{"date": str(day)} for day in range(1, 6)]}]
    }

    result = await mlb.get_mlb_player_game_log("660271", "hitting", "2025", last_n=3)

    assert result["stats"][0]["splits"] == [
        {"date": "3"},
        {"date": "4"},
        {"date": "5"},
    ]
    assert fake_client.calls == [("get_person_game_log", "660271", "hitting", "2025")]


def test_nonpositive_last_n_returns_all_games() -> None:
    """A nonpositive limit explicitly requests all available games."""
    schedule = {
        "dates": [
            {
                "games": [
                    {"id": 1, "status": {"abstractGameState": "Final"}},
                    {"id": 2, "status": {"abstractGameState": "Final"}},
                ]
            }
        ]
    }
    game_log = {"stats": [{"splits": [{"id": 1}, {"id": 2}]}]}

    assert (
        mlb._last_n_schedule_games(schedule, 0)["dates"][0]["games"]
        == schedule["dates"][0]["games"]
    )
    assert mlb._last_n_splits(game_log, -1) == game_log


def test_schedule_limit_excludes_live_games() -> None:
    """Historical schedule results never include in-progress games."""
    schedule = {
        "dates": [
            {
                "games": [
                    {"id": 1, "status": {"abstractGameState": "Final"}},
                    {"id": 2, "status": {"abstractGameState": "Live"}},
                ]
            }
        ]
    }

    result = mlb._last_n_schedule_games(schedule, 10)

    assert [game["id"] for game in result["dates"][0]["games"]] == [1]

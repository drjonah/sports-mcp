"""Tests for the MLB Stats API async client."""

import httpx
import pytest
import respx

from sports_mcp.apis._exceptions import APIError, RateLimitError
from sports_mcp.apis.mlb import MLBClient

BASE = "https://statsapi.mlb.com/api/v1"


@respx.mock
async def test_get_team_sends_no_params() -> None:
    """get_team hits /teams/{id} with no query params."""
    route = respx.get(f"{BASE}/teams/133").mock(
        return_value=httpx.Response(200, json={"teams": [{"id": 133}]})
    )
    async with MLBClient() as client:
        data = await client.get_team("133")

    assert data == {"teams": [{"id": 133}]}
    assert dict(route.calls.last.request.url.params) == {}


@respx.mock
async def test_get_team_stats_sends_all_params() -> None:
    """get_team_stats forwards stats, group, and season as query params."""
    route = respx.get(f"{BASE}/teams/133/stats").mock(
        return_value=httpx.Response(200, json={"stats": []})
    )
    async with MLBClient() as client:
        data = await client.get_team_stats("133", group="hitting", season="2024")

    assert data == {"stats": []}
    assert dict(route.calls.last.request.url.params) == {
        "stats": "season",
        "group": "hitting",
        "season": "2024",
    }


@respx.mock
async def test_list_teams_sends_sport_id() -> None:
    """list_teams sends sportId=1."""
    route = respx.get(f"{BASE}/teams").mock(
        return_value=httpx.Response(200, json={"teams": []})
    )
    async with MLBClient() as client:
        data = await client.list_teams()

    assert data == {"teams": []}
    assert dict(route.calls.last.request.url.params) == {"sportId": "1"}


@respx.mock
async def test_get_person_sends_no_params() -> None:
    """get_person hits /people/{id} with no query params."""
    route = respx.get(f"{BASE}/people/592450").mock(
        return_value=httpx.Response(200, json={"people": [{"id": 592450}]})
    )
    async with MLBClient() as client:
        data = await client.get_person("592450")

    assert data == {"people": [{"id": 592450}]}
    assert dict(route.calls.last.request.url.params) == {}


@respx.mock
async def test_get_person_stats_sends_all_params() -> None:
    """get_person_stats forwards stats, group, and season as query params."""
    route = respx.get(f"{BASE}/people/592450/stats").mock(
        return_value=httpx.Response(200, json={"stats": []})
    )
    async with MLBClient() as client:
        data = await client.get_person_stats("592450", group="pitching", season="2024")

    assert data == {"stats": []}
    assert dict(route.calls.last.request.url.params) == {
        "stats": "season",
        "group": "pitching",
        "season": "2024",
    }


@respx.mock
async def test_get_venue_sends_hydrate() -> None:
    """get_venue sends hydrate=fieldInfo."""
    route = respx.get(f"{BASE}/venues/15").mock(
        return_value=httpx.Response(200, json={"venues": [{"id": 15}]})
    )
    async with MLBClient() as client:
        data = await client.get_venue("15")

    assert data == {"venues": [{"id": 15}]}
    assert dict(route.calls.last.request.url.params) == {
        "hydrate": "fieldInfo,location"
    }


@respx.mock
async def test_list_venues_sends_sport_id() -> None:
    """list_venues sends sportId=1 and hydrate=fieldInfo."""
    route = respx.get(f"{BASE}/venues").mock(
        return_value=httpx.Response(200, json={"venues": []})
    )
    async with MLBClient() as client:
        data = await client.list_venues()

    assert data == {"venues": []}
    assert dict(route.calls.last.request.url.params) == {
        "sportId": "1",
        "hydrate": "fieldInfo",
    }


@respx.mock
async def test_search_people_sends_names_param() -> None:
    """search_people sends the name as the 'names' query param."""
    route = respx.get(f"{BASE}/people/search").mock(
        return_value=httpx.Response(200, json={"people": [{"id": 660271}]})
    )
    async with MLBClient() as client:
        data = await client.search_people("Ohtani")

    assert data == {"people": [{"id": 660271}]}
    assert dict(route.calls.last.request.url.params) == {"names": "Ohtani"}


@respx.mock
async def test_get_team_roster_with_season() -> None:
    """get_team_roster sends the season param when provided."""
    route = respx.get(f"{BASE}/teams/119/roster").mock(
        return_value=httpx.Response(200, json={"roster": []})
    )
    async with MLBClient() as client:
        data = await client.get_team_roster("119", season="2025")

    assert data == {"roster": []}
    assert dict(route.calls.last.request.url.params) == {"season": "2025"}


@respx.mock
async def test_get_team_roster_without_season() -> None:
    """get_team_roster sends no params when season is omitted."""
    route = respx.get(f"{BASE}/teams/119/roster").mock(
        return_value=httpx.Response(200, json={"roster": []})
    )
    async with MLBClient() as client:
        data = await client.get_team_roster("119")

    assert data == {"roster": []}
    assert dict(route.calls.last.request.url.params) == {}


@respx.mock
async def test_get_person_game_log_sends_all_params() -> None:
    """get_person_game_log sends stats=gameLog, group, and season."""
    route = respx.get(f"{BASE}/people/660271/stats").mock(
        return_value=httpx.Response(200, json={"stats": []})
    )
    async with MLBClient() as client:
        data = await client.get_person_game_log(
            "660271", group="pitching", season="2025"
        )

    assert data == {"stats": []}
    assert dict(route.calls.last.request.url.params) == {
        "stats": "gameLog",
        "group": "pitching",
        "season": "2025",
    }


@respx.mock
async def test_rate_limit_raises() -> None:
    """A 429 response raises RateLimitError."""
    respx.get(f"{BASE}/teams/133").mock(return_value=httpx.Response(429))
    async with MLBClient() as client:
        with pytest.raises(RateLimitError):
            await client.get_team("133")


@respx.mock
async def test_error_status_raises() -> None:
    """A non-2xx response raises APIError with the status code."""
    respx.get(f"{BASE}/people/1").mock(return_value=httpx.Response(500))
    async with MLBClient() as client:
        with pytest.raises(APIError) as excinfo:
            await client.get_person("1")

    assert excinfo.value.status_code == 500


@respx.mock
async def test_invalid_json_raises() -> None:
    """A body that isn't valid JSON raises APIError."""
    respx.get(f"{BASE}/people/1").mock(
        return_value=httpx.Response(200, text="not json")
    )
    async with MLBClient() as client:
        with pytest.raises(APIError):
            await client.get_person("1")


# -- get_schedule --------------------------------------------------------------


@respx.mock
async def test_get_schedule_with_date() -> None:
    """get_schedule sends sportId and date."""
    route = respx.get(f"{BASE}/schedule").mock(
        return_value=httpx.Response(200, json={"dates": []})
    )
    async with MLBClient() as client:
        data = await client.get_schedule(date="2025-07-04")

    assert data == {"dates": []}
    assert dict(route.calls.last.request.url.params) == {
        "sportId": "1",
        "date": "2025-07-04",
    }


@respx.mock
async def test_get_schedule_with_range_and_team() -> None:
    """get_schedule forwards all non-None params."""
    route = respx.get(f"{BASE}/schedule").mock(
        return_value=httpx.Response(200, json={"dates": []})
    )
    async with MLBClient() as client:
        data = await client.get_schedule(
            start_date="2025-07-01",
            end_date="2025-07-04",
            team_id="119",
            hydrate="linescore",
        )

    assert data == {"dates": []}
    assert dict(route.calls.last.request.url.params) == {
        "sportId": "1",
        "startDate": "2025-07-01",
        "endDate": "2025-07-04",
        "teamId": "119",
        "hydrate": "linescore",
    }


@respx.mock
async def test_get_schedule_omits_none_params() -> None:
    """get_schedule only sends sportId when all other params are None."""
    route = respx.get(f"{BASE}/schedule").mock(
        return_value=httpx.Response(200, json={"dates": []})
    )
    async with MLBClient() as client:
        await client.get_schedule()

    assert dict(route.calls.last.request.url.params) == {"sportId": "1"}


# -- get_standings -------------------------------------------------------------


@respx.mock
async def test_get_standings_defaults() -> None:
    """get_standings sends leagueId and standingsTypes by default."""
    route = respx.get(f"{BASE}/standings").mock(
        return_value=httpx.Response(200, json={"records": []})
    )
    async with MLBClient() as client:
        data = await client.get_standings()

    assert data == {"records": []}
    assert dict(route.calls.last.request.url.params) == {
        "leagueId": "103,104",
        "standingsTypes": "regularSeason",
    }


@respx.mock
async def test_get_standings_with_season() -> None:
    """get_standings forwards the season param."""
    route = respx.get(f"{BASE}/standings").mock(
        return_value=httpx.Response(200, json={"records": []})
    )
    async with MLBClient() as client:
        data = await client.get_standings(season="2024")

    assert data == {"records": []}
    assert dict(route.calls.last.request.url.params) == {
        "leagueId": "103,104",
        "standingsTypes": "regularSeason",
        "season": "2024",
    }

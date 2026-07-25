"""MLB MCP tools with cache-first fetching."""

from collections.abc import Awaitable, Callable
from datetime import UTC, datetime, timedelta
from datetime import date as date_cls
from typing import Any

from fastmcp.tools import tool

from sports_mcp.apis.mlb import MLBClient
from sports_mcp.cache.cache import get_cached, set_cached
from sports_mcp.constants import (
    MLB_LEAGUE,
    SOURCE_MLB,
    SPORT_BASEBALL,
)

# Cache TTLs
SHORT_TTL = timedelta(minutes=10)  # today/future schedule, live standings
LONG_TTL = timedelta(hours=24)  # completed games and past results
TEAM_LIST_TTL = timedelta(days=7)  # league's roster of teams
STATS_TTL = timedelta(hours=6)  # season stats update after each game
VENUE_TTL = timedelta(days=30)  # venues almost never change

# Schedule window for team schedule lookups
SCHEDULE_WINDOW_DAYS = 14


def _schedule_ttl(date: str) -> timedelta:
    """Return a shorter TTL for today/future dates, longer for the past.

    Args:
        date: The event date, formatted ``YYYY-MM-DD``.

    Returns:
        :data:`LONG_TTL` for dates before today (results are final),
        otherwise :data:`SHORT_TTL`.
    """
    try:
        event_date = date_cls.fromisoformat(date)
    except ValueError:
        return SHORT_TTL
    return LONG_TTL if event_date < datetime.now(UTC).date() else SHORT_TTL


def _without_copyright(payload: dict[str, Any]) -> dict[str, Any]:
    """Return an MLB payload without its top-level copyright notice."""
    return {key: value for key, value in payload.items() if key != "copyright"}


def _last_n_schedule_games(payload: dict[str, Any], last_n: int) -> dict[str, Any]:
    """Return a schedule payload containing only its last N completed games."""
    remaining = last_n if last_n > 0 else None
    dates: list[dict[str, Any]] = []
    for date_group in reversed(payload.get("dates", [])):
        games = [
            game
            for game in date_group.get("games", [])
            if game.get("status", {}).get("abstractGameState") == "Final"
        ]
        if not games or remaining == 0:
            continue
        kept_games = games if remaining is None else games[-remaining:]
        kept_group = {**date_group, "games": kept_games}
        if "totalItems" in kept_group:
            kept_group["totalItems"] = len(kept_games)
        if "totalGames" in kept_group:
            kept_group["totalGames"] = len(kept_games)
        dates.append(kept_group)
        if remaining is not None:
            remaining -= len(kept_games)

    dates.reverse()
    result = {**payload, "dates": dates}
    game_count = sum(len(date_group["games"]) for date_group in dates)
    if "totalItems" in result:
        result["totalItems"] = game_count
    if "totalGames" in result:
        result["totalGames"] = game_count
    return result


def _last_n_splits(payload: dict[str, Any], last_n: int) -> dict[str, Any]:
    """Return a stats payload containing only its last N game-log splits."""
    if last_n <= 0:
        return payload

    result = {**payload}
    result["stats"] = [
        {**stat_group, "splits": stat_group.get("splits", [])[-last_n:]}
        for stat_group in payload.get("stats", [])
    ]
    return result


def _cache_key(
    *,
    subject_type: str,
    subject_id: str,
    stat_type: str,
    season: str = "",
    league: str = MLB_LEAGUE,
) -> str:
    """Join the parts identifying an MLB payload into one opaque cache key.

    The source is left out because it names the cache collection instead.

    Args:
        subject_type: Cache subject category, e.g. ``"team"``.
        subject_id: Identifier for the subject within its category.
        stat_type: The kind of data cached, e.g. ``"stats_hitting"``.
        season: Optional season component of the key.
        league: League component of the key (empty for sport-level data).

    Returns:
        The cache key.
    """
    return ":".join(
        (SPORT_BASEBALL, league, season, subject_type, subject_id, stat_type)
    )


async def _cached_fetch_mlb(
    *,
    subject_type: str,
    subject_id: str,
    stat_type: str,
    fetch: Callable[[MLBClient], Awaitable[dict[str, Any]]],
    ttl: timedelta,
    season: str = "",
    league: str = MLB_LEAGUE,
) -> dict[str, Any]:
    """Cache-first fetch using the official MLB Stats API.

    Args:
        subject_type: Cache subject category, e.g. ``"team"``.
        subject_id: Identifier for the subject within its category.
        stat_type: The kind of data cached, e.g. ``"stats_hitting"``.
        fetch: Coroutine factory that performs the API call given a client.
        ttl: How long the freshly fetched payload stays valid.
        season: Optional season component of the cache key.
        league: League component of the cache key (empty for sport-level data).

    Returns:
        The cached or freshly fetched JSON payload.
    """
    key = _cache_key(
        subject_type=subject_type,
        subject_id=subject_id,
        stat_type=stat_type,
        season=season,
        league=league,
    )
    cached = await get_cached(key, collection=SOURCE_MLB)
    if cached is not None:
        return _without_copyright(cached)
    async with MLBClient() as client:
        payload = _without_copyright(await fetch(client))
    await set_cached(key, payload, collection=SOURCE_MLB, ttl=ttl)
    return payload


# ---------------------------------------------------------------------------
# Schedules
# ---------------------------------------------------------------------------


@tool
async def get_mlb_slate(date: str) -> dict[str, Any]:
    """Get all MLB games scheduled on a date with probable pitchers.

    Args:
        date: The date to look up, formatted ``YYYY-MM-DD``.

    Returns:
        MLB Stats API payload with a ``"dates"`` list containing games
        for the requested date, including probable starting pitchers.
    """
    return await _cached_fetch_mlb(
        subject_type="slate",
        subject_id=date,
        stat_type="schedule",
        fetch=lambda client: client.get_schedule(date=date, hydrate="probablePitcher"),
        ttl=_schedule_ttl(date),
    )


@tool
async def get_mlb_recent_results(last_n: int = 10) -> dict[str, Any]:
    """Get the most recent completed MLB games across the league.

    Returns up to the requested number of games from the last 3 days with
    linescore data.

    Args:
        last_n: Maximum games to return. Defaults to 10; use 0 or a negative
            value to return every completed game in the 3-day window.

    Returns:
        MLB Stats API schedule payload with a ``"dates"`` list of
        recent games including inning-by-inning scores.
    """
    today = datetime.now(UTC).date()
    start = (today - timedelta(days=3)).isoformat()
    end = today.isoformat()
    payload = await _cached_fetch_mlb(
        subject_type="league",
        subject_id="mlb",
        stat_type="recent",
        fetch=lambda client: client.get_schedule(
            start_date=start, end_date=end, hydrate="linescore"
        ),
        ttl=SHORT_TTL,
    )
    return _last_n_schedule_games(payload, last_n)


@tool
async def get_mlb_team_schedule(
    team_id: str, direction: str = "next", last_n: int = 10
) -> dict[str, Any]:
    """Get a team's upcoming or recent games.

    Args:
        team_id: MLB team ID, e.g. ``"119"`` for the Dodgers.
        direction: ``"next"`` for upcoming games with probable pitchers,
            or ``"last"`` for recently completed games with linescores.
        last_n: Maximum historical games to return for ``direction="last"``.
            Defaults to 10; use 0 or a negative value for all completed games
            in the window.

    Returns:
        MLB Stats API schedule payload with the team's games.

    Raises:
        ValueError: If ``direction`` is not ``"next"`` or ``"last"``.
    """
    today = datetime.now(UTC).date()
    if direction == "next":
        start = today.isoformat()
        end = (today + timedelta(days=SCHEDULE_WINDOW_DAYS)).isoformat()
        return await _cached_fetch_mlb(
            subject_type="team",
            subject_id=team_id,
            stat_type="schedule_next",
            fetch=lambda client: client.get_schedule(
                team_id=team_id,
                start_date=start,
                end_date=end,
                hydrate="probablePitcher",
            ),
            ttl=SHORT_TTL,
        )
    if direction == "last":
        start = (today - timedelta(days=SCHEDULE_WINDOW_DAYS)).isoformat()
        end = today.isoformat()
        payload = await _cached_fetch_mlb(
            subject_type="team",
            subject_id=team_id,
            stat_type="schedule_last",
            fetch=lambda client: client.get_schedule(
                team_id=team_id,
                start_date=start,
                end_date=end,
                hydrate="linescore",
            ),
            ttl=LONG_TTL,
        )
        return _last_n_schedule_games(payload, last_n)
    raise ValueError("direction must be 'next' or 'last'")


# ---------------------------------------------------------------------------
# Standings
# ---------------------------------------------------------------------------


@tool
async def get_mlb_standings(season: str | None = None) -> dict[str, Any]:
    """Get the current MLB standings.

    Args:
        season: Optional season, e.g. ``"2024"``. Defaults to the current
            standings.

    Returns:
        MLB Stats API payload with a ``"records"`` list of division
        standings including W/L, GB, ranks, and streak.
    """
    return await _cached_fetch_mlb(
        subject_type="standings",
        subject_id="mlb",
        stat_type="standings",
        season=season or "",
        fetch=lambda client: client.get_standings(season=season),
        ttl=SHORT_TTL,
    )


# ---------------------------------------------------------------------------
# Teams
# ---------------------------------------------------------------------------


@tool
async def list_mlb_teams() -> dict[str, Any]:
    """List all MLB teams with their IDs, names, divisions, and venues.

    Returns:
        MLB Stats API payload with a ``"teams"`` list.
    """
    return await _cached_fetch_mlb(
        subject_type="teamlist",
        subject_id="mlb",
        stat_type="teams",
        fetch=lambda client: client.list_teams(),
        ttl=TEAM_LIST_TTL,
    )


@tool
async def get_mlb_team_stats(team_id: str, group: str, season: str) -> dict[str, Any]:
    """Get a team's season hitting or pitching statistics.

    Args:
        team_id: MLB team ID, e.g. ``"133"`` for Oakland.
        group: ``"hitting"`` or ``"pitching"``.
        season: Four-digit season year, e.g. ``"2025"``.

    Returns:
        MLB Stats API payload with a ``"stats"`` list.

    Raises:
        ValueError: If ``group`` is not ``"hitting"`` or ``"pitching"``.
    """
    if group not in ("hitting", "pitching"):
        raise ValueError("group must be 'hitting' or 'pitching'")
    return await _cached_fetch_mlb(
        subject_type="team",
        subject_id=team_id,
        stat_type=f"stats_{group}",
        season=season,
        fetch=lambda client: client.get_team_stats(team_id, group=group, season=season),
        ttl=STATS_TTL,
    )


@tool
async def get_mlb_team_roster(
    team_id: str, season: str | None = None
) -> dict[str, Any]:
    """Get a team's active roster with player IDs.

    Use this to discover player IDs for a specific team.

    Args:
        team_id: MLB team ID, e.g. ``"119"`` for the Dodgers.
        season: Optional four-digit season year, e.g. ``"2025"``.

    Returns:
        MLB Stats API payload with a ``"roster"`` list, each entry
        containing ``person`` (with ``id`` and ``fullName``),
        ``jerseyNumber``, and ``position``.
    """
    return await _cached_fetch_mlb(
        subject_type="roster",
        subject_id=team_id,
        stat_type="roster",
        season=season or "",
        fetch=lambda client: client.get_team_roster(team_id, season=season),
        ttl=SHORT_TTL,
    )


# ---------------------------------------------------------------------------
# Players
# ---------------------------------------------------------------------------


@tool
async def search_mlb_player(name: str) -> dict[str, Any]:
    """Search for an MLB player by name.

    Use this to find a player's MLB person ID before looking up their
    stats or profile.

    Args:
        name: Full or partial player name, e.g. ``"Ohtani"`` or
            ``"Shohei Ohtani"``.

    Returns:
        MLB Stats API payload with a ``"people"`` list of matching players,
        each containing ``id``, ``fullName``, ``currentTeam``, etc.
    """
    return await _cached_fetch_mlb(
        subject_type="search",
        subject_id=name.lower(),
        stat_type="player_search",
        fetch=lambda client: client.search_people(name),
        ttl=SHORT_TTL,
    )


@tool
async def get_mlb_player_profile(person_id: str) -> dict[str, Any]:
    """Get an MLB player's profile (name, position, team, etc.).

    Args:
        person_id: MLB person ID, e.g. ``"592450"``.

    Returns:
        MLB Stats API payload with a ``"people"`` list (one item).
    """
    return await _cached_fetch_mlb(
        subject_type="player",
        subject_id=person_id,
        stat_type="profile",
        fetch=lambda client: client.get_person(person_id),
        ttl=TEAM_LIST_TTL,
    )


@tool
async def get_mlb_player_stats(
    person_id: str, group: str, season: str
) -> dict[str, Any]:
    """Get a player's season hitting or pitching statistics.

    Args:
        person_id: MLB person ID, e.g. ``"592450"``.
        group: ``"hitting"`` or ``"pitching"``.
        season: Four-digit season year, e.g. ``"2025"``.

    Returns:
        MLB Stats API payload with a ``"stats"`` list.

    Raises:
        ValueError: If ``group`` is not ``"hitting"`` or ``"pitching"``.
    """
    if group not in ("hitting", "pitching"):
        raise ValueError("group must be 'hitting' or 'pitching'")
    return await _cached_fetch_mlb(
        subject_type="player",
        subject_id=person_id,
        stat_type=f"stats_{group}",
        season=season,
        fetch=lambda client: client.get_person_stats(
            person_id, group=group, season=season
        ),
        ttl=STATS_TTL,
    )


@tool
async def get_mlb_player_game_log(
    person_id: str, group: str, season: str, last_n: int = 10
) -> dict[str, Any]:
    """Get a player's game-by-game stats for a season.

    Returns the player's most recent games for the season and stat group.
    Use :func:`get_mlb_player_stats` for season averages and rates.

    Args:
        person_id: MLB person ID, e.g. ``"660271"`` for Shohei Ohtani.
        group: ``"hitting"`` or ``"pitching"``.
        season: Four-digit season year, e.g. ``"2025"``.
        last_n: Maximum games to return. Defaults to 10; use 0 or a negative
            value to return the full season game log.

    Returns:
        MLB Stats API payload with a ``"stats"`` list containing
        per-game splits with date, opponent, and full stat line.

    Raises:
        ValueError: If ``group`` is not ``"hitting"`` or ``"pitching"``.
    """
    if group not in ("hitting", "pitching"):
        raise ValueError("group must be 'hitting' or 'pitching'")
    payload = await _cached_fetch_mlb(
        subject_type="player",
        subject_id=person_id,
        stat_type=f"gamelog_{group}",
        season=season,
        fetch=lambda client: client.get_person_game_log(
            person_id, group=group, season=season
        ),
        ttl=SHORT_TTL,
    )
    return _last_n_splits(payload, last_n)


# ---------------------------------------------------------------------------
# Venues
# ---------------------------------------------------------------------------


@tool
async def get_mlb_venue(venue_id: str) -> dict[str, Any]:
    """Get an MLB venue's details including field dimensions and location.

    Args:
        venue_id: MLB venue ID, e.g. ``"15"`` for Chase Field.

    Returns:
        MLB Stats API payload with a ``"venues"`` list (one item)
        including ``fieldInfo`` (capacity, turf type, roof type, wall
        heights and distances) and ``location`` (city, state,
        coordinates).
    """
    return await _cached_fetch_mlb(
        subject_type="venue",
        subject_id=venue_id,
        stat_type="detail",
        fetch=lambda client: client.get_venue(venue_id),
        ttl=VENUE_TTL,
        league="",
    )


@tool
async def list_mlb_venues() -> dict[str, Any]:
    """List all MLB venues with field info.

    Returns:
        MLB Stats API payload with a ``"venues"`` list including
        ``fieldInfo`` (capacity, turf type, roof type, dimensions).
    """
    return await _cached_fetch_mlb(
        subject_type="venuelist",
        subject_id="mlb",
        stat_type="venues",
        fetch=lambda client: client.list_venues(),
        ttl=VENUE_TTL,
        league="",
    )

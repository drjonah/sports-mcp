"""Async client for the MLB Stats API.

See https://statsapi.mlb.com for the full endpoint reference.
"""

from typing import Any

from sports_mcp.apis.base import BaseClient

BASE_URL = "https://statsapi.mlb.com/api/v1"
MLB_TIMEOUT = 5.0


class MLBClient(BaseClient):
    """Async wrapper around the MLB Stats API."""

    def __init__(self, timeout: float = MLB_TIMEOUT) -> None:
        """Initialize the client."""
        super().__init__(BASE_URL, timeout)

    async def get_team(self, team_id: str) -> dict[str, Any]:
        """Look up a single MLB team by its ID.

        Args:
            team_id: The MLB team ID, e.g. ``"133"`` for Oakland.

        Returns:
            JSON payload with a ``"teams"`` list (one item).
        """
        return await self.request(f"teams/{team_id}")

    async def get_team_stats(
        self,
        team_id: str,
        *,
        group: str,
        season: str,
    ) -> dict[str, Any]:
        """Get a team's season statistics.

        Args:
            team_id: The MLB team ID.
            group: Stat group — ``"hitting"`` or ``"pitching"``.
            season: Four-digit season year, e.g. ``"2025"``.

        Returns:
            JSON payload with a ``"stats"`` list.
        """
        return await self.request(
            f"teams/{team_id}/stats",
            {"stats": "season", "group": group, "season": season},
        )

    async def list_teams(self) -> dict[str, Any]:
        """List all MLB teams.

        Returns:
            JSON payload with a ``"teams"`` list.
        """
        return await self.request("teams", {"sportId": 1})

    async def get_person(self, person_id: str) -> dict[str, Any]:
        """Look up a player profile by person ID.

        Args:
            person_id: The MLB person ID, e.g. ``"592450"``.

        Returns:
            JSON payload with a ``"people"`` list (one item).
        """
        return await self.request(f"people/{person_id}")

    async def get_person_stats(
        self,
        person_id: str,
        *,
        group: str,
        season: str,
    ) -> dict[str, Any]:
        """Get a player's season statistics.

        Args:
            person_id: The MLB person ID.
            group: Stat group — ``"hitting"`` or ``"pitching"``.
            season: Four-digit season year, e.g. ``"2025"``.

        Returns:
            JSON payload with a ``"stats"`` list.
        """
        return await self.request(
            f"people/{person_id}/stats",
            {"stats": "season", "group": group, "season": season},
        )

    async def search_people(self, name: str) -> dict[str, Any]:
        """Search for players by name.

        Args:
            name: Full or partial player name, e.g. ``"Ohtani"``.

        Returns:
            JSON payload with a ``"people"`` list of matching players.
        """
        return await self.request("people/search", {"names": name})

    async def get_team_roster(
        self,
        team_id: str,
        *,
        season: str | None = None,
    ) -> dict[str, Any]:
        """Get a team's active roster.

        Args:
            team_id: The MLB team ID.
            season: Optional four-digit season year.

        Returns:
            JSON payload with a ``"roster"`` list of players.
        """
        params: dict[str, Any] = {}
        if season is not None:
            params["season"] = season
        return await self.request(f"teams/{team_id}/roster", params or None)

    async def get_person_game_log(
        self,
        person_id: str,
        *,
        group: str,
        season: str,
    ) -> dict[str, Any]:
        """Get a player's game-by-game stats for a season.

        Args:
            person_id: The MLB person ID.
            group: Stat group — ``"hitting"`` or ``"pitching"``.
            season: Four-digit season year, e.g. ``"2025"``.

        Returns:
            JSON payload with a ``"stats"`` list containing per-game splits.
        """
        return await self.request(
            f"people/{person_id}/stats",
            {"stats": "gameLog", "group": group, "season": season},
        )

    async def get_venue(self, venue_id: str) -> dict[str, Any]:
        """Look up a venue with field dimensions.

        Args:
            venue_id: The MLB venue ID, e.g. ``"15"`` for Chase Field.

        Returns:
            JSON payload with a ``"venues"`` list (one item),
            including ``fieldInfo`` with dimensions.
        """
        return await self.request(
            f"venues/{venue_id}", {"hydrate": "fieldInfo,location"}
        )

    async def list_venues(self) -> dict[str, Any]:
        """List all MLB venues.

        Returns:
            JSON payload with a ``"venues"`` list.
        """
        return await self.request("venues", {"sportId": 1, "hydrate": "fieldInfo"})

    async def get_schedule(
        self,
        *,
        sport_id: int = 1,
        date: str | None = None,
        start_date: str | None = None,
        end_date: str | None = None,
        team_id: str | None = None,
        hydrate: str | None = None,
    ) -> dict[str, Any]:
        """Fetch the MLB schedule for a date, range, and/or team.

        Args:
            sport_id: Sport filter (``1`` = MLB).
            date: Single date, formatted ``YYYY-MM-DD``.
            start_date: Range start, formatted ``YYYY-MM-DD``.
            end_date: Range end, formatted ``YYYY-MM-DD``.
            team_id: Optional MLB team ID filter.
            hydrate: Optional hydration, e.g. ``"linescore"``.

        Returns:
            JSON payload with a ``"dates"`` list of game groups.
        """
        params: dict[str, Any] = {"sportId": sport_id}
        if date is not None:
            params["date"] = date
        if start_date is not None:
            params["startDate"] = start_date
        if end_date is not None:
            params["endDate"] = end_date
        if team_id is not None:
            params["teamId"] = team_id
        if hydrate is not None:
            params["hydrate"] = hydrate
        return await self.request("schedule", params)

    async def get_standings(
        self,
        *,
        league_id: str = "103,104",
        season: str | None = None,
        standings_types: str = "regularSeason",
    ) -> dict[str, Any]:
        """Fetch MLB standings.

        Args:
            league_id: League IDs, e.g. ``"103,104"`` for AL + NL.
            season: Four-digit year, e.g. ``"2025"``.
            standings_types: Type of standings, e.g. ``"regularSeason"``.

        Returns:
            JSON payload with a ``"records"`` list of division standings.
        """
        params: dict[str, Any] = {
            "leagueId": league_id,
            "standingsTypes": standings_types,
        }
        if season is not None:
            params["season"] = season
        return await self.request("standings", params)

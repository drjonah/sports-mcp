# CLAUDE.md

## Commands

```bash
# Install dependencies
uv sync

# Run the server
uv run sports-mcp

# Lint
uv run ruff check .
uv run ruff format .

# Run all tests
uv run pytest

# Run a single test file
uv run pytest tests/test_mlb_tools.py

# Run a single test by name
uv run pytest tests/test_mlb_tools.py::test_slate_calls_schedule_with_date

# Pre-commit hooks
uv run pre-commit run --all-files
```

## Architecture

MCP server built on [FastMCP](https://github.com/jlowin/fastmcp). Entry point is `src/sports_mcp/main.py`, which:
1. Calls `setup_database()` to create/migrate the SQLite schema
2. Starts the MCP server with `FileSystemProvider` pointed at `src/sports_mcp/tools/`

**Tool auto-discovery**: Any file in `src/sports_mcp/tools/` that uses the `@tool` decorator from `fastmcp.tools` is auto-discovered by `FileSystemProvider`. Add new sport modules there — no registration needed.

**Data flow**: MCP tool call → `_cached_fetch_mlb()` in `tools/mlb.py` → checks `stats_cache` SQLite table → on miss, calls `MLBClient` (httpx async, `statsapi.mlb.com`) → stores result → returns payload.

**Cache layer** (`src/sports_mcp/database/`):
- `setup.py`: Schema DDL + `get_connection()` for a process-wide singleton connection (WAL mode)
- `cache.py`: `get_cached` / `set_cached` keyed by a single opaque string — `_cached_fetch_mlb` joins `source:sport:league:season:subject_type:subject_id:stat_type` so the cache layer stays sport-agnostic
- DB file lives at `.sports_cache/sports_cache.db` (gitignored)
- TTLs: 10 min for current/future data, 24 h for completed games, 7 days for team lists

**API client** (`src/sports_mcp/apis/mlb.py`): Async wrapper around the MLB Stats API (`statsapi.mlb.com/api/v1`). No API key required. Covers schedules, standings, player/team stats, rosters, and venues.

**Testing pattern**: Tests use `monkeypatch` to swap `get_connection` for an in-memory SQLite DB and `MLBClient` for a `FakeMLBClient` that records calls. No network hits in tests.

## API docs

Endpoint references live in `docs/apis/`. Use `_template.md` when adding a new API. Documented so far: `mlb.md` (MLB Stats API).

## Adding a new sport

1. Create `src/sports_mcp/tools/<sport>.py`
2. Import `@tool` from `fastmcp.tools`, define async tool functions with Google-style docstrings
3. Add any new API client methods to `src/sports_mcp/apis/` (create a new client module extending `BaseClient`)
4. Add sport/league constants to `src/sports_mcp/constants.py`
5. Tests go in `tests/test_<sport>_tools.py` following the `FakeMLBClient` + `memory_db` fixture pattern

**Important:** Live data is not allowed.

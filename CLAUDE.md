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

MCP server built on [FastMCP](https://github.com/jlowin/fastmcp). Entry point is `src/sports_mcp/main.py`. The module-level `mcp` object registers a `FileSystemProvider` pointed at `src/sports_mcp/tools/`; `main()` only adds logging and the stdio run loop. Keep it that way — a hosted deployment imports `main.py:mcp` directly and never calls `main()`, so anything required for the server to work must happen at import time or lazily.

**Tool auto-discovery**: Any file in `src/sports_mcp/tools/` that uses the `@tool` decorator from `fastmcp.tools` is auto-discovered by `FileSystemProvider`. Add new sport modules there — no registration needed.

**Data flow**: MCP tool call → `_cached_fetch_mlb()` in `tools/mlb.py` → checks the in-memory cache → on miss, calls `MLBClient` (httpx async, `statsapi.mlb.com`) → stores result → returns payload.

**Cache layer** (`src/sports_mcp/cache/`) — see `docs/caching.md` for the full picture:
- `store.py`: `get_store()` returns a lazily-created, process-wide `MemoryStore` (from `py-key-value-aio`) behind a `LimitSizeWrapper`, bounded to 256 entries per collection and 512 KB per entry. `reset_store()` empties it, for tests.
- `cache.py`: async `get_cached` / `set_cached`, addressed by a collection plus a single opaque key — `_cache_key()` in `tools/mlb.py` joins `sport:league:season:subject_type:subject_id:stat_type` and passes `collection=SOURCE_MLB`, so the cache layer stays sport-agnostic
- Nothing touches disk. The cache is empty on startup and gone on shutdown.
- TTLs: 10 min for current/future data, 6 h for season stats, 24 h for completed games, 7 days for team lists, 30 days for venues

**API client** (`src/sports_mcp/apis/mlb.py`): Async wrapper around the MLB Stats API (`statsapi.mlb.com/api/v1`). No API key required. Covers schedules, standings, player/team stats, rosters, and venues.

**Testing pattern**: The `memory_cache` fixture calls `reset_store()` around each test for an empty cache, and `monkeypatch` swaps `MLBClient` for a `FakeMLBClient` that records calls. No network hits in tests.

## API docs

Endpoint references live in `docs/apis/`. Use `_template.md` when adding a new API. Documented so far: `mlb.md` (MLB Stats API).

## Adding a new sport

1. Create `src/sports_mcp/tools/<sport>.py`
2. Import `@tool` from `fastmcp.tools`, define async tool functions with Google-style docstrings
3. Add any new API client methods to `src/sports_mcp/apis/` (create a new client module extending `BaseClient`)
4. Add sport/league constants to `src/sports_mcp/constants.py`
5. Tests go in `tests/test_<sport>_tools.py` following the `FakeMLBClient` + `memory_cache` fixture pattern

**Important:** Live data is not allowed.

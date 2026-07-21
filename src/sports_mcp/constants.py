import os
from pathlib import Path

PACKAGE_DIR = Path(__file__).parent
BASE_DIR = PACKAGE_DIR.parent.parent

TOOLS_DIR = PACKAGE_DIR / "tools"


def _running_from_source_checkout() -> bool:
    """True if BASE_DIR looks like a real sports-mcp repo root, not site-packages."""
    try:
        return (BASE_DIR / "pyproject.toml").is_file()
    except OSError:
        return False


def _default_cache_dir() -> Path:
    """Resolve the cache directory.

    Order of preference:
    1. ``SPORTS_MCP_CACHE_DIR`` env var - explicit override, always wins.
    2. ``<repo-root>/.sports_cache`` - the historical location, used only when
       we can confirm we're actually in a source checkout (BASE_DIR contains
       a pyproject.toml). Once installed via pip/uv, BASE_DIR resolves into
       site-packages/venv internals, which is often read-only or wiped on
       redeploy, so we must not blindly write there.
    3. A per-user cache dir (honors XDG_CACHE_HOME, else ~/.cache) - a sane,
       normally-writable default for installed/deployed runs.
    """
    env_override = os.environ.get("SPORTS_MCP_CACHE_DIR")
    if env_override:
        return Path(env_override).expanduser()

    if _running_from_source_checkout():
        return BASE_DIR / ".sports_cache"

    xdg_cache_home = os.environ.get("XDG_CACHE_HOME")
    cache_home = Path(xdg_cache_home) if xdg_cache_home else Path.home() / ".cache"
    return cache_home / "sports-mcp"


CACHE_DIR = _default_cache_dir()
DB_FILE = CACHE_DIR / "sports_cache.db"

# MLB Stats API
SOURCE_MLB = "mlb"
SPORT_BASEBALL = "Baseball"
MLB_LEAGUE = "mlb"

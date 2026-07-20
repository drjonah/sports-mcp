from pathlib import Path

PACKAGE_DIR = Path(__file__).parent
BASE_DIR = PACKAGE_DIR.parent.parent

TOOLS_DIR = PACKAGE_DIR / "tools"
CACHE_DIR = BASE_DIR / ".sports_cache"
CACHE_DIR.mkdir(parents=True, exist_ok=True)

DB_FILE = CACHE_DIR / "sports_cache.db"

# MLB Stats API
SOURCE_MLB = "mlb"
SPORT_BASEBALL = "Baseball"
MLB_LEAGUE = "mlb"

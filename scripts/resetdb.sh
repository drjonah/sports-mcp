#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"
DB_DIR="${REPO_ROOT}/.sports_cache"
DB_FILE="${DB_DIR}/sports_cache.db"

rm -f "${DB_FILE}" "${DB_FILE}-wal" "${DB_FILE}-shm"

uv run python -c "from sports_mcp.database.setup import setup_database; setup_database()"

echo "DB cleared and recreated at ${DB_FILE}"

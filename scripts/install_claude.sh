#!/usr/bin/env bash
# Connect sports-mcp to Claude Code (CLI) and/or Claude Desktop (config file).
# Sourced by build.sh, or run directly: ./scripts/install_claude.sh
set -euo pipefail

INSTALL_SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
INSTALL_REPO_ROOT="$(cd "${INSTALL_SCRIPT_DIR}/.." && pwd)"
INSTALL_DOCS_DIR="${INSTALL_REPO_ROOT}/docs"

print_claude_docs() {
    local doc="${INSTALL_DOCS_DIR}/claude_setup.md"
    [ -f "${doc}" ] || { echo "Missing ${doc}"; return 1; }
    echo
    sed "s|REPO_PATH|${INSTALL_REPO_ROOT}|g" "${doc}"
}

# Register with the Claude Code CLI. Non-zero if the CLI is absent or the add fails.
install_claude_code() {
    command -v claude >/dev/null 2>&1 || return 1
    claude mcp add sports-mcp -- uv run --directory "${INSTALL_REPO_ROOT}" sports-mcp
}

# Merge the sports-mcp block into the Claude Desktop config.
# Echoes the config path on success, or a reason on failure (non-zero exit).
install_claude_desktop() {
    python3 - "${INSTALL_REPO_ROOT}" 2>&1 <<'PY'
import json, os, shutil, sys

home = os.path.expanduser("~")  # honors $HOME (used by the safe test)
if sys.platform == "darwin":
    path = os.path.join(
        home, "Library", "Application Support", "Claude", "claude_desktop_config.json"
    )
elif sys.platform.startswith("win"):
    base = os.environ.get("APPDATA") or os.path.join(home, "AppData", "Roaming")
    path = os.path.join(base, "Claude", "claude_desktop_config.json")
else:
    print("Claude Desktop is not available on this OS.")
    sys.exit(1)

repo = sys.argv[1]
data = {}
if os.path.exists(path) and os.path.getsize(path) > 0:
    try:
        with open(path) as f:
            data = json.load(f)
    except json.JSONDecodeError:
        print(f"Existing config is not valid JSON; left untouched: {path}")
        sys.exit(1)
    shutil.copy2(path, path + ".bak")

os.makedirs(os.path.dirname(path), exist_ok=True)
data.setdefault("mcpServers", {})
data["mcpServers"]["sports-mcp"] = {
    "command": "uv",
    "args": ["run", "--directory", repo, "sports-mcp"],
}
with open(path, "w") as f:
    json.dump(data, f, indent=2)
    f.write("\n")
print(path)
PY
}

# Attempt both targets; fall back to printed instructions if neither worked.
connect_claude() {
    local did_any=0 cfg=""

    if install_claude_code; then
        echo "Registered with Claude Code CLI. Verify: claude mcp list"
        did_any=1
    else
        echo "Claude Code CLI not registered (CLI not found, or already added)."
    fi

    if cfg="$(install_claude_desktop)"; then
        echo "Added to Claude Desktop config: ${cfg}"
        echo "Restart Claude Desktop to load sports-mcp."
        did_any=1
    else
        echo "Claude Desktop not configured: ${cfg}"
    fi

    if [ "${did_any}" -eq 0 ]; then
        echo "Auto-install unavailable — manual steps:"
        print_claude_docs
    fi
}

# Run interactively only when executed directly (not when sourced).
if [ "${BASH_SOURCE[0]}" = "${0}" ]; then
    connect_claude
fi

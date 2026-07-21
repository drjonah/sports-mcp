#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"

cd "${REPO_ROOT}"

if ! command -v python3 >/dev/null 2>&1; then
    echo "Error: python3 not found." >&2
    echo "Install Python 3.13+ from https://www.python.org/downloads/ and re-run." >&2
    exit 1
fi

if ! python3 -c 'import sys; raise SystemExit(0 if sys.version_info >= (3, 13) else 1)'; then
    PY_VERSION="$(python3 -c 'import sys; print(f"{sys.version_info.major}.{sys.version_info.minor}")')"
    echo "Error: Python 3.13+ required (found ${PY_VERSION})." >&2
    echo "Install Python 3.13+ from https://www.python.org/downloads/ and re-run." >&2
    exit 1
fi
echo "Using Python $(python3 -c 'import sys; print(f"{sys.version_info.major}.{sys.version_info.minor}")')"

if ! command -v uv &> /dev/null; then
    read -p "uv is not installed. Do you want to download and install it now? (y/N): " response

    case "$response" in
        [yY][eE][sS]|[yY])
            echo "Downloading and installing uv..."
            curl -LsSf https://astral.sh/uv/install.sh | sh

            if [ -f "$HOME/.bashrc" ]; then
                source "$HOME/.bashrc"
            elif [ -f "$HOME/.zshrc" ]; then
                source "$HOME/.zshrc"
            fi
            ;;
        *)
            echo "Skipping uv installation; this is required"
            echo "Error: uv (the package manager) not found." >&2
            echo "Install it with:" >&2
            echo "    curl -LsSf https://astral.sh/uv/install.sh | sh" >&2
            echo "Docs: https://docs.astral.sh/uv/getting-started/installation/" >&2
            echo "Then re-run this script." >&2
            exit 1
            ;;
    esac
else
    echo "uv is already installed at $(command -v uv)"
fi

echo "Syncing dependencies with uv..."
uv sync
echo "Dependencies installed."

source "${SCRIPT_DIR}/install_claude.sh"

if [ ! -t 0 ]; then
    echo
    echo "Setup complete. Run the server with: uv run sports-mcp"
    echo "Connect to Claude later with: ./scripts/install_claude.sh"
    exit 0
fi

echo
read -r -p "Auto-install sports-mcp for Claude now? (y/N) " ans
case "$ans" in
    [yY]*) connect_claude ;;
    *)     print_claude_docs ;;
esac

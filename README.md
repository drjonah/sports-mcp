# sports-mcp

A [Model Context Protocol](https://modelcontextprotocol.io) (MCP) server that
exposes sports stats to AI assistants like Claude. It runs locally and speaks
MCP over stdio, so any MCP-capable client can launch it and call its tools.

Currently exposed tools:

- `get_sports_stats(sport: str)` — returns stats for the given sport.

## Prerequisites

- Python 3.13+ ([download](https://www.python.org/downloads/))
- [uv](https://docs.astral.sh/uv/) package manager:

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

## Install

Clone the repo, then run the build script. It checks your environment, installs
dependencies with `uv sync`, and prints connection instructions for the platform
you choose:

```bash
git clone <repo-url> sports-mcp
cd sports-mcp
./scripts/build.sh
```

Prefer to do it manually? Just run:

```bash
uv sync
```

## Run locally

```bash
uv run sports-mcp
```

The server communicates over stdio and is normally launched by your MCP client
rather than run standalone, so a bare `uv run sports-mcp` will simply wait for a
client to connect. Use it to confirm the command starts without errors.

## Configuration

- `SPORTS_MCP_CACHE_DIR` — directory for the SQLite cache file. Defaults to
  `.sports_cache/` at the repo root when running from a source checkout, or
  `~/.cache/sports-mcp` otherwise (e.g. when installed as a package on a
  deploy host). Set this if the default location isn't writable.

## Connect to the MCP

| Service   | Docs      |
| --------- | --------- |
| Claude    | [setup](docs/claude_setup.md)

## Development

```bash
uv run ruff check .
uv run pre-commit run --all-files
```

## FAQ

1. Why is my cache so large?

The MCP will cache as much data as it can to improve speeds and lessen the
number of API calls. To reset the cache, run:

```bash
# Ensure in root of sports-mcp dir
./scripts/resetdb.sh
```

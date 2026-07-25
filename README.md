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

## Caching

Responses from the sports APIs are cached in memory for as long as they stay
fresh — 10 minutes for today's slate, 30 days for a ballpark's dimensions — so
repeated questions about the same game or player don't re-hit the upstream API.

The cache lives entirely in the server process. There is nothing to configure,
nothing is written to disk, and restarting the server starts you over with an
empty cache. See [docs/caching.md](docs/caching.md) for the design.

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

1. How do I clear the cache?

Restart the server. The cache is held in memory only, so it goes away with the
process. There is no cache file to delete.

2. Is the data I get back live?

Not always. A response can be up to its TTL old — see the table in
[docs/caching.md](docs/caching.md). Fast-moving data like today's schedule uses
a 10-minute TTL; data that rarely changes is cached far longer.

# Caching

`sports-mcp` caches every upstream API response in memory, inside the server
process. There is no cache file and no external cache service, so the server
runs the same way on your laptop as it does on a deploy host with a read-only
or ephemeral filesystem.

## How a tool call is served

```
tool call -> _cached_fetch_mlb() -> get_cached() -> hit?  -> return payload
                                                 -> miss? -> MLBClient (statsapi.mlb.com)
                                                          -> set_cached()
                                                          -> return payload
```

Everything above `MLBClient` lives in `src/sports_mcp/cache/`:

- `store.py` builds the store: a `MemoryStore` from
  [py-key-value-aio](https://github.com/strawgate/py-key-value) behind a
  `LimitSizeWrapper`. `get_store()` creates it on first use and hands the same
  instance to every later call.
- `cache.py` exposes `get_cached()` and `set_cached()`, the only two functions
  tool modules should need.

## Keys

Cached payloads are addressed by a **collection** plus an opaque **key**. The
collection is the data source (`mlb`), and the key joins everything else that
makes the payload unique:

```
sport:league:season:subject_type:subject_id:stat_type
```

For example, Ohtani's 2025 hitting stats are stored under collection `mlb` and
key `Baseball:mlb:2025:player:660271:stats_hitting`.

`tools/mlb.py` builds those keys in `_cache_key()`. The cache layer itself never
parses them, which keeps it sport-agnostic — a new sport module just picks its
own collection name and key parts.

## Expiry

Each tool passes a TTL suited to how fast its data goes stale. These constants
live at the top of `src/sports_mcp/tools/mlb.py`:

| Constant        | TTL    | Used for                                  |
| --------------- | ------ | ----------------------------------------- |
| `SHORT_TTL`     | 10 min | Today's slate, live standings, rosters    |
| `STATS_TTL`     | 6 h    | Season stat lines, which update per game  |
| `LONG_TTL`      | 24 h   | Completed games, where results are final  |
| `TEAM_LIST_TTL` | 7 days | Team lists and player profiles            |
| `VENUE_TTL`     | 30 day | Venues, which almost never change         |

`get_mlb_slate` picks between `SHORT_TTL` and `LONG_TTL` per request: a date in
the past is already final, so it earns the longer TTL.

## Bounds

An in-process cache shares the server's memory budget, so `store.py` caps it on
two axes:

- `MAX_ENTRIES_PER_COLLECTION` (256) — past this, the least recently used entry
  is evicted.
- `MAX_ITEM_BYTES` (512 KB) — larger payloads, such as a full-season game log,
  are returned to the caller but not stored. `set_cached()` drops them silently,
  so a write is never a guarantee that the next read will hit.

Worst case is roughly 128 MB per collection, which fits comfortably in the
1 GB a hosted deployment gets.

## What this means in practice

The cache is a latency and politeness optimization, not a source of truth.
It is empty on startup and disappears on shutdown, so **restarting the server
clears the cache**. On a platform that runs several instances, each one keeps
its own copy and a request may land on a cold instance. That is fine here: the
MLB Stats API is free and needs no key, so a miss costs one extra HTTP request.

If upstream load ever becomes a real problem, `get_store()` is the single place
to change. `py-key-value-aio` ships `RedisStore`, `PostgreSQLStore`, and others
behind the same `AsyncKeyValue` interface, so pointing the cache at a shared
backend does not touch any tool code.

## Testing

Tests never share cache state. The `memory_cache` fixture in
`tests/test_mlb_tools.py` calls `reset_store()` before and after each test, so
every test starts with an empty cache and a fresh `FakeMLBClient`. Asserting
that a second identical tool call leaves `fake_client.calls` at length 1 is the
standard way to prove a cache hit.

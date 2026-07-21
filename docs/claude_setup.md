# Connect sports-mcp to Claude

`sports-mcp` speaks MCP over stdio, so Claude launches it as a subprocess. You do
not run the server yourself; you just register the command Claude should spawn.

## Claude Code (CLI)

Register the server with a single command:

```bash
claude mcp add sports-mcp -- uv run --directory REPO_PATH sports-mcp
```

Then verify it is connected:

```bash
claude mcp list
```

## Claude Desktop (config file)

**1. Open the config file:**

```bash
open ~/Library/Application\ Support/Claude/claude_desktop_config.json
```

If the file does not exist yet, create it:

```bash
mkdir -p ~/Library/Application\ Support/Claude
touch ~/Library/Application\ Support/Claude/claude_desktop_config.json
```

**2. Add the `sports-mcp` entry.**

If the file is empty or new, paste this as the entire contents (replacing `REPO_PATH` with the absolute path to this repo):

```json
{
  "mcpServers": {
    "sports-mcp": {
      "command": "uv",
      "args": ["run", "--directory", "REPO_PATH", "sports-mcp"]
    }
  }
}
```

If the file already has other MCP servers, add only the `sports-mcp` block inside the existing `mcpServers` object:

```json
{
  "mcpServers": {
    "some-other-server": { "...": "..." },
    "sports-mcp": {
      "command": "uv",
      "args": ["run", "--directory", "REPO_PATH", "sports-mcp"]
    }
  }
}
```

**3. Restart Claude Desktop** after saving, then look for `sports-mcp` in the tools menu.

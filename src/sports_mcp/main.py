import asyncio
import logging

from fastmcp import FastMCP
from fastmcp.server.providers import FileSystemProvider

from sports_mcp.constants import TOOLS_DIR
from sports_mcp.database.setup import setup_database

mcp = FastMCP(
    "Sports Stats Server",
    instructions="A sports stats server that provides stats for various sports.",
    version="0.1.0",
    providers=[
        FileSystemProvider(root=TOOLS_DIR),
    ],
)


async def main() -> None:
    """Initialize the cache database and run the MCP server."""
    logging.basicConfig(
        level=logging.INFO,
        format="%(name)s | %(levelname)s | %(message)s",
    )
    setup_database()
    await mcp.run_async()


def cli() -> None:
    """Run the MCP server (synchronous entry point for the console script)."""
    asyncio.run(main())


if __name__ == "__main__":
    cli()

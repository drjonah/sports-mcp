import asyncio
import logging

from fastmcp import FastMCP
from fastmcp.server.providers import FileSystemProvider

from sports_mcp.constants import TOOLS_DIR

mcp = FastMCP(
    "Sports Stats Server",
    instructions="A sports stats server that provides stats for various sports.",
    version="0.1.0",
    providers=[
        FileSystemProvider(root=TOOLS_DIR),
    ],
)


async def main() -> None:
    """Run the MCP server over stdio."""
    logging.basicConfig(
        level=logging.INFO,
        format="%(name)s | %(levelname)s | %(message)s",
    )
    await mcp.run_async()


def cli() -> None:
    """Run the MCP server (synchronous entry point for the console script)."""
    asyncio.run(main())


if __name__ == "__main__":
    cli()

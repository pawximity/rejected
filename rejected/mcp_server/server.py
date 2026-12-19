import logging

from mcp.server import MCPServer

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("mcp.server")


mcp = MCPServer("rejected")


@mcp.tool()
def health_check():
    """Verify that the Rejected MCP server is working."""
    logger.info("Checking server response")
    return "Because disappointment deserves a schema."


def main():
    logger.info("Starting server")
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()

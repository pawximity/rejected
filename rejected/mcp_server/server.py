import logging

from mcp.server import MCPServer

from rejected.mcp_server import (
    application_events,
    applications,
    industries,
    resume_types,
)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("mcp.server")


mcp = MCPServer("rejected")

# events
mcp.add_tool(application_events.add, name="add_application_events")
mcp.add_tool(application_events.list, name="list_application_events")

# applications
mcp.add_tool(applications.add, name="add_application")
mcp.add_tool(applications.list, name="list_applications")
mcp.add_tool(applications.remove, name="remove_application")
mcp.add_tool(applications.update, name="update_application")

# resume types
mcp.add_tool(resume_types.add, name="add_resume_type")
mcp.add_tool(resume_types.list, name="list_resume_types")
mcp.add_tool(resume_types.remove, name="remove_resume_type")
mcp.add_tool(resume_types.update, name="update_resume_type")

# industries
mcp.add_tool(industries.add, name="add_industry")
mcp.add_tool(industries.list, name="list_industries")
mcp.add_tool(industries.remove, name="remove_industry")
mcp.add_tool(industries.update, name="update_industry")


@mcp.tool()
def health_check() -> str:
    """Verify that the Rejected MCP server is working."""
    logger.info("Checking server response")
    return "Because disappointment deserves a schema."


def main():
    logger.info("Starting server")
    try:
        mcp.run(transport="stdio")
    except KeyboardInterrupt:
        logger.info("Shutdown invoked")
    finally:
        logger.info("Shutting down server")


if __name__ == "__main__":
    main()

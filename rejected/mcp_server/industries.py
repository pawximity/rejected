import logging

from mcp.server.mcpserver.exceptions import ToolError

from rejected.database.connection import transaction
from rejected.exceptions import RejectedError
from rejected.models.industry import Industry
from rejected.service import industry_service

logger = logging.getLogger(__name__)


def add(industry_name: str) -> Industry:
    """Create a new industry for categorizing job applications.

    Args:
        industry_name: Unique name of an industry, such as
            "Healthcare" or "E-Commerce".

    Returns:
        The newly created industry.
    """
    try:
        with transaction() as conn:
            return industry_service.create(conn, industry_name)
    except RejectedError as e:
        logger.warning("Failed to add industry: %s", e)
        raise ToolError(str(e)) from e
    except Exception as e:
        logger.exception("Unexpected error creating industry: %s", e)
        raise ToolError("Unable to create industry.") from e


def list() -> list[Industry]:
    """Retrieve all existing industries used to categorize job applications.

    Use this tool to identify valid industry names before creating
    or updating a job application.

    Returns:
        A list of industries containing their unique IDs and names.
    """
    try:
        with transaction() as conn:
            return industry_service.list_all(conn)
    except RejectedError as e:
        logger.warning("Failed to list industries: %s", e)
        raise ToolError(str(e)) from e
    except Exception as e:
        logger.exception("Unexpected error listing industries: %s", e)
        raise ToolError("Unable to list industries.") from e


def remove(industry_id: int):
    """Permanently remove an existing industry.

    An industry cannot be removed while it is associated with existing
    job applications. Obtain user approval before invoking this tool.

    Args:
        industry_id: Unique ID of the industry to remove.
    """
    try:
        with transaction() as conn:
            industry_service.remove(conn, industry_id)
    except RejectedError as e:
        logger.warning("Failed to remove industry: %s", e)
        raise ToolError(str(e)) from e
    except Exception as e:
        logger.exception("Unexpected error removing industry: %s", e)
        raise ToolError("Unable to remove industry.") from e


def update(industry_id: int, industry_name: str) -> Industry:
    """Rename an existing industry.

    Args:
        industry_id: Unique ID of the existing industry to update.
        industry_name: New, unique name for the industry.

    Returns:
        The updated industry.
    """
    try:
        with transaction() as conn:
            return industry_service.update(conn, industry_id, industry_name)
    except RejectedError as e:
        logger.warning("Failed to update industry: %s", e)
        raise ToolError(str(e)) from e
    except Exception as e:
        logger.exception("Unexpected error updating industry: %s", e)
        raise ToolError("Unable to update industry.") from e

import logging

from mcp.server.mcpserver.exceptions import ToolError

from rejected.database.connection import transaction
from rejected.exceptions import RejectedError
from rejected.models.application_event import ApplicationEvent
from rejected.service import application_event_service

logger = logging.getLogger(__name__)


def add(
    application_id: int,
    event_type: str,
    occurred_at: str,
    notes: str | None = None,
) -> ApplicationEvent:
    """Record a new event for an existing job application.

    Args:
        application_id: Unique ID of the existing job application.
        event_type: Supported application event type.
        occurred_at: Date the event occurred in MM/DD/YYYY or YYYY-MM-DD format.
        notes: Optional additional details or context about the event.

    Returns:
        The newly created application event.
    """
    try:
        with transaction() as conn:
            return application_event_service.create(
                conn, application_id, event_type, occurred_at, notes
            )
    except RejectedError as e:
        logger.warning("Failed to add application event: %s", e)
        raise ToolError(str(e)) from e
    except Exception as e:
        logger.exception("Unexpected error creating application event: %s", e)
        raise ToolError("Unable to create application event.") from e


def list() -> list[ApplicationEvent]:
    """Retrieve the event history for all job applications.

    Returns:
        A list of application events containing the associated application
        ID, event type, occurrence date, and any recorded notes.
    """
    try:
        with transaction() as conn:
            return application_event_service.list_all(conn)
    except RejectedError as e:
        logger.warning("Failed to list application events: %s", e)
        raise ToolError(str(e)) from e
    except Exception as e:
        logger.exception("Unexpected error listing application events: %s", e)
        raise ToolError("Unable to list application events.") from e

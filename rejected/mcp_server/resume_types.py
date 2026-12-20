import logging

from mcp.server.mcpserver.exceptions import ToolError

from rejected.database.connection import transaction
from rejected.exceptions import RejectedError
from rejected.models.resume_type import ResumeType
from rejected.service import resume_type_service

logger = logging.getLogger(__name__)


def add(resume_type_name: str) -> ResumeType:
    """Create a new resume type for categorizing job applications.

    Args:
        resume_type_name: Unique name of the resume type, such as
            "Backend Engineering" or "Data Engineering".

    Returns:
        The newly created resume type.
    """
    try:
        with transaction() as conn:
            return resume_type_service.create(conn, resume_type_name)
    except RejectedError as e:
        logger.warning("Failed to add resume type: %s", e)
        raise ToolError(str(e)) from e
    except Exception as e:
        logger.exception("Unexpected error creating resume type: %s", e)
        raise ToolError("Unable to create resume type.") from e


def list() -> list[ResumeType]:
    """Retrieve all existing resume types used to categorize job applications.

    Use this tool to identify valid resume type names before creating
    or updating a job application.

    Returns:
        A list of resume types containing their unique IDs and names.
    """
    try:
        with transaction() as conn:
            return resume_type_service.list_all(conn)
    except RejectedError as e:
        logger.warning("Failed to list resume types: %s", e)
        raise ToolError(str(e)) from e
    except Exception as e:
        logger.exception("Unexpected error listing resume types: %s", e)
        raise ToolError("Unable to list resume types.") from e


def remove(resume_type_id: int):
    """Permanently remove an existing resume type.

    A resume type cannot be removed while it is associated with existing
    job applications. Obtain user approval before invoking this tool.

    Args:
        resume_type_id: Unique ID of the resume type to remove.
    """
    try:
        with transaction() as conn:
            resume_type_service.remove(conn, resume_type_id)
    except RejectedError as e:
        logger.warning("Failed to remove resume type: %s", e)
        raise ToolError(str(e)) from e
    except Exception as e:
        logger.exception("Unexpected error removing resume type: %s", e)
        raise ToolError("Unable to remove resume type.") from e


def update(resume_type_id: int, resume_type_name: str) -> ResumeType:
    """Rename an existing resume type.

    Args:
        resume_type_id: Unique ID of the existing resume type to update.
        resume_type_name: New, unique name for the resume type.

    Returns:
        The updated resume type.
    """
    try:
        with transaction() as conn:
            return resume_type_service.update(conn, resume_type_id, resume_type_name)
    except RejectedError as e:
        logger.warning("Failed to update resume type: %s", e)
        raise ToolError(str(e)) from e
    except Exception as e:
        logger.exception("Unexpected error updating resume type: %s", e)
        raise ToolError("Unable to update resume type.") from e

import logging

from mcp.server.mcpserver.exceptions import ToolError

from rejected.database.connection import transaction
from rejected.exceptions import RejectedError
from rejected.models.application import Application
from rejected.service import application_service

logger = logging.getLogger(__name__)


def add(
    company: str,
    role: str,
    resume_type: str,
    applied_at: str | None = None,
    source: str = "other",
    industry: str | None = None,
) -> Application:
    """Record a new job application.

    Args:
        company: Name of the company the application was submitted to.
        role: Job title of the position applied for.
        applied_at: Date the application was submitted in MM/DD/YYYY or YYYY-MM-DD format.
        resume_type: Name of an existing resume type used for the application.
        source: Source of the job posting or application, such as LinkedIn,
            Indeed, company website, or referral. Defaults to "other".
        industry: Optional industry category associated with the company.
            Must match an existing industry name. Use list_industries to
            identify valid categories. Omit if the industry is unknown
            or cannot be confidently determined.

    Returns:
        The newly created application.
    """
    try:
        with transaction() as conn:
            return application_service.create(
                conn, company, role, applied_at, resume_type, source, industry
            )
    except RejectedError as e:
        logger.warning("Failed to add application: %s", e)
        raise ToolError(str(e)) from e
    except Exception as e:
        logger.exception("Unexpected error creating application: %s", e)
        raise ToolError("Unable to create application.") from e


def list() -> list[Application]:
    """Retrieve all recorded job applications.

    Returns:
        A list of job applications containing their unique IDs, company
        names, job titles, application dates, resume type IDs, and sources.
        Returns an empty list if no applications exist.
    """
    try:
        with transaction() as conn:
            return application_service.list_all(conn)
    except RejectedError as e:
        logger.warning("Failed to list applications: %s", e)
        raise ToolError(str(e)) from e
    except Exception as e:
        logger.exception("Unexpected error listing applications: %s", e)
        raise ToolError("Unable to list applications.") from e


def remove(application_id: int):
    """Permanently remove a job application and its associated event history.

    Args:
        application_id: Unique ID of the existing job application to remove.
    """
    try:
        with transaction() as conn:
            application_service.remove(conn, application_id)
    except RejectedError as e:
        logger.warning("Failed to remove application: %s", e)
        raise ToolError(str(e)) from e
    except Exception as e:
        logger.exception("Unexpected error removing application: %s", e)
        raise ToolError("Unable to remove application.") from e


def update(
    application_id: int,
    company: str,
    role: str,
    resume_type: str,
    applied_at: str | None = None,
    source: str = "other",
    industry: str | None = None,
) -> Application:
    """Update an existing job application.

    Args:
        application_id: Unique ID of the existing job application to update.
        company: Updated name of the company.
        role: Updated job title of the position applied for.
        applied_at: Application submission date in MM/DD/YYYY or YYYY-MM-DD format.
        resume_type: Name of an existing resume type used for the application.
        source: Source of the job posting or application. Defaults to "other".
        industry: Optional industry category associated with the company.
            Must match an existing industry name. Use list_industries to
            identify valid categories. Preserve the existing industry
            unless intentionally changing it. Omit or provide None to
            clear the industry.

    Returns:
        The updated application.

    All application fields must be provided. Retrieve the existing application
    first and preserve any values that do not need to change.
    """
    try:
        with transaction() as conn:
            return application_service.update(
                conn,
                application_id,
                company,
                role,
                applied_at,
                resume_type,
                source,
                industry,
            )
    except RejectedError as e:
        logger.warning("Failed to update application: %s", e)
        raise ToolError(str(e)) from e
    except Exception as e:
        logger.exception("Unexpected error updating application: %s", e)
        raise ToolError("Unable to update application.") from e

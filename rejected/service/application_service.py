import sqlite3
from datetime import datetime

import repository.application_repository as application_repository
import repository.resume_type_repository as resume_type_repository
from error import ResourceNotFoundError, ValidationError
from models.application import Application
from models.application_event import ApplicationEvent
from repository import application_event_repository


def list_applications(conn: sqlite3.Connection) -> list[Application]:
    applications = application_repository.find_all(conn)
    if not applications:
        raise ResourceNotFoundError("No applications found")
    return applications


def list_applications_by_company(
    conn: sqlite3.Connection, company: str
) -> list[Application]:
    applications = application_repository.find_by_company(conn, company)
    if not applications:
        raise ResourceNotFoundError(f"No applications found for {company}")
    return applications


def create_application(
    conn: sqlite3.Connection,
    company: str,
    role: str,
    applied_at: str,
    resume_type_name: str,
    source: str = None,
) -> Application:
    normalized_applied_at = normalize_date(applied_at)
    resume_type = resume_type_repository.find_by_name(conn, resume_type_name)
    if resume_type is None:
        raise ResourceNotFoundError(f"Resume type not found: {resume_type_name}")
    application = application_repository.insert(
        conn, company, role, normalized_applied_at, resume_type.id, source
    )
    if application is None:
        raise RuntimeError(f"Failed to create application for {role} at {company}")
    return application


def update_application(
    conn: sqlite3.Connection,
    application_id: int,
    company: str,
    role: str,
    applied_at: str,
    resume_type_name: str,
    source: str = None,
) -> Application:
    normalized_applied_at = normalize_date(applied_at)
    resume_type = resume_type_repository.find_by_name(conn, resume_type_name)
    if resume_type is None:
        raise ResourceNotFoundError(f"Resume type not found: {resume_type_name}")
    updated_application = application_repository.update(
        conn,
        application_id,
        company,
        role,
        normalized_applied_at,
        resume_type.id,
        source,
    )
    if updated_application is None:
        raise RuntimeError(f"Failed to update application for {application_id}")
    return updated_application


def remove_application(conn: sqlite3.Connection, application_id: int) -> bool:
    application_event_repository.delete_by_application_id(conn, application_id)
    if not application_repository.delete(conn, application_id):
        raise ResourceNotFoundError(f"No application found for {application_id}")
    return True


def list_events(conn: sqlite3.Connection) -> list[ApplicationEvent]:
    application_events = application_event_repository.find_all(conn)
    if not application_events:
        raise ResourceNotFoundError("No application events found")
    return application_events


def normalize_date(date: str) -> str:
    date_format = "%m/%d/%Y"
    try:
        date_value = datetime.strptime(date, date_format)
        return date_value.strftime(date_format)
    except ValueError:
        raise ValidationError(f"Invalid date format {date}")

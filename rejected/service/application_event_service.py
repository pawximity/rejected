import sqlite3
from datetime import datetime

import repository.application_repository as application_repository
from error import ResourceNotFoundError, ValidationError
from models.application_event import ApplicationEvent
from models.application_event_types import ApplicationEventType
from repository import application_event_repository


def list_all(conn: sqlite3.Connection) -> list[ApplicationEvent]:
    return application_event_repository.find_all(conn)


def list_by_company(conn: sqlite3.Connection, company: str) -> list[ApplicationEvent]:
    return application_event_repository.find_by_company(conn, company)


def list_by_application(
    conn: sqlite3.Connection,
    application_id: int,
) -> list[ApplicationEvent]:
    return application_event_repository.find_by_application_id(conn, application_id)


def create(
    conn: sqlite3.Connection,
    application_id: int,
    event_type: str,
    occurred_at: str,
    notes: str | None,
) -> ApplicationEvent:
    normalized_occurred_at = normalize_date(occurred_at)
    normalized_event_type = normalize_event_type(event_type)
    application = application_repository.find(conn, application_id)
    if application is None:
        raise ResourceNotFoundError(f"Application not found for ID {application_id}")
    event = application_event_repository.insert(
        conn, application.id, normalized_event_type.value, normalized_occurred_at, notes
    )
    if event is None:
        raise RuntimeError(
            f"Failed to create {normalized_event_type.value} event for {application.id}"
        )
    return event


def remove(conn: sqlite3.Connection, application_event_id: int) -> bool:
    if not application_event_repository.delete(conn, application_event_id):
        raise ResourceNotFoundError(f"No event found for {application_event_id}")
    return True


def normalize_date(date: str) -> str:
    try:
        return datetime.strptime(date, "%m/%d/%Y").date().isoformat()
    except ValueError as exc:
        raise ValidationError(f"Invalid date format {date}") from exc


def normalize_event_type(event_type_name: str) -> ApplicationEventType:
    try:
        return ApplicationEventType(event_type_name.strip().upper())
    except ValueError as exc:
        raise ValidationError(f"Invalid event type {event_type_name}") from exc

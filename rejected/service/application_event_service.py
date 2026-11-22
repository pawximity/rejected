import sqlite3
from datetime import datetime

import repository.application_repository as application_repository
from error import ResourceNotFoundError, ValidationError
from models.application_event import ApplicationEvent
from models.application_event_types import ApplicationEventType
from repository import application_event_repository


def list_events(conn: sqlite3.Connection) -> list[ApplicationEvent]:
    application_events = application_event_repository.find_all(conn)
    if not application_events:
        raise ResourceNotFoundError("No application events found")
    return application_events


def list_events_by_company(
    conn: sqlite3.Connection, company: str
) -> list[ApplicationEvent]:
    application_events = application_event_repository.find_by_company(conn, company)
    if not application_events:
        raise ResourceNotFoundError(f"No application events found for {company}")
    return application_events


def create_event(
    conn: sqlite3.Connection,
    application_id: int,
    company: str,
    role: str,
    event_type: str,
    occurred_at: str,
    notes: str = None,
) -> ApplicationEvent:
    application = application_repository.find(conn, application_id)
    if application is None:
        raise ResourceNotFoundError(f"Application not found for {role} at {company}")
    normalized_occurred_at = normalize_date(occurred_at)
    normalized_event_type = normalize_event_type(event_type)
    event = application_event_repository.insert(
        conn, application.id, normalized_event_type.value, normalized_occurred_at, notes
    )
    if event is None:
        raise RuntimeError(
            f"Failed to create {normalized_event_type.value} event for {role} at {company}"
        )
    return event


def remove_event(conn: sqlite3.Connection, application_event_id: int) -> bool:
    if not application_event_repository.delete(conn, application_event_id):
        raise ResourceNotFoundError(f"No event found for {application_event_id}")
    return True


def normalize_date(date: str) -> str:
    date_format = "%m/%d/%Y"
    try:
        date_value = datetime.strptime(date, date_format)
        return date_value.strftime(date_format)
    except ValueError:
        raise ValidationError(f"Invalid date format {date}")


def normalize_event_type(event_type_name: str) -> ApplicationEventType:
    try:
        event_type = ApplicationEventType(event_type_name)
        return event_type
    except ValueError:
        raise ValidationError(f"Invalid event type {event_type_name}")

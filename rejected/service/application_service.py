import sqlite3

from rejected.exceptions import ResourceNotFoundError
from rejected.models.application import Application
from rejected.repository import (
    application_event_repository,
    application_repository,
    resume_type_repository,
)
from rejected.util.date_normalization import normalize_date


def list_all(conn: sqlite3.Connection) -> list[Application]:
    return application_repository.find_all(conn)


def list_by_company(conn: sqlite3.Connection, company: str) -> list[Application]:
    return application_repository.find_by_company(conn, company)


def create(
    conn: sqlite3.Connection,
    company: str,
    role: str,
    applied_at: str | None,
    resume_type_name: str,
    source: str | None,
) -> Application:
    normalized_applied_at = None
    if applied_at:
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


def update(
    conn: sqlite3.Connection,
    application_id: int,
    company: str,
    role: str,
    applied_at: str | None,
    resume_type_name: str,
    source: str | None,
) -> Application:
    normalized_applied_at = None
    if applied_at:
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
        raise ResourceNotFoundError(f"No application found for {application_id}")
    return updated_application


def remove(conn: sqlite3.Connection, application_id: int) -> bool:
    application_event_repository.delete_by_application_id(conn, application_id)
    if not application_repository.delete(conn, application_id):
        raise ResourceNotFoundError(f"No application found for {application_id}")
    return True

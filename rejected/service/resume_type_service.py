import sqlite3

from rejected.exceptions import ResourceNotFoundError, ValidationError
from rejected.models.resume_type import ResumeType
from rejected.repository import resume_type_repository


def list_all(conn: sqlite3.Connection) -> list[ResumeType]:
    return resume_type_repository.find_all(conn)


def create(
    conn: sqlite3.Connection,
    resume_type_name: str,
) -> ResumeType:
    normalized_name = normalize_name(resume_type_name)
    existing_resume_type = resume_type_repository.find_by_name(conn, normalized_name)
    if existing_resume_type is not None:
        raise ValidationError(f"Resume type with name {normalized_name} already exists")
    resume_type = resume_type_repository.insert(conn, normalized_name)
    if resume_type is None:
        raise RuntimeError(f"Failed to create resume type {normalized_name}")
    return resume_type


def remove(conn: sqlite3.Connection, resume_type_id: int) -> bool:
    try:
        if not resume_type_repository.delete(conn, resume_type_id):
            raise ResourceNotFoundError(f"No resume type found for {resume_type_id}")
    except sqlite3.IntegrityError as e:
        if e.sqlite_errorcode == sqlite3.SQLITE_CONSTRAINT_FOREIGNKEY:
            raise ValidationError(
                f"Cannot remove resume type {resume_type_id} because it is referenced by one or more applications"
            ) from e
        raise
    return True


def update(
    conn: sqlite3.Connection,
    resume_type_id: int,
    resume_type_name: str,
) -> ResumeType:
    normalized_name = normalize_name(resume_type_name)
    existing_resume_type = resume_type_repository.find_by_name(conn, normalized_name)
    if existing_resume_type is not None and existing_resume_type.id != resume_type_id:
        raise ValidationError(f"Resume type with name {normalized_name} already exists")
    updated_resume_type = resume_type_repository.update(
        conn, resume_type_id, normalized_name
    )
    if updated_resume_type is None:
        raise ResourceNotFoundError(f"No resume type found for {resume_type_id}")
    return updated_resume_type


def normalize_name(name: str) -> str:
    normalized_name = name.strip()
    if not normalized_name:
        raise ValidationError("Resume type name cannot be empty")
    return normalized_name

import sqlite3

from rejected.exceptions import ResourceNotFoundError, ValidationError
from rejected.models.industry import Industry
from rejected.repository import industry_repository


def list_all(conn: sqlite3.Connection) -> list[Industry]:
    return industry_repository.find_all(conn)


def create(
    conn: sqlite3.Connection,
    industry_name: str,
) -> Industry:
    normalized_name = normalize_name(industry_name)
    existing_industry = industry_repository.find_by_name(conn, normalized_name)
    if existing_industry is not None:
        raise ValidationError(f"Industry with name {normalized_name} already exists")
    industry = industry_repository.insert(conn, normalized_name)
    if industry is None:
        raise RuntimeError(f"Failed to create industry {normalized_name}")
    return industry


def remove(conn: sqlite3.Connection, industry_id: int) -> bool:
    try:
        if not industry_repository.delete(conn, industry_id):
            raise ResourceNotFoundError(f"No industry found for {industry_id}")
    except sqlite3.IntegrityError as e:
        if e.sqlite_errorcode == sqlite3.SQLITE_CONSTRAINT_FOREIGNKEY:
            raise ValidationError(
                f"Cannot remove industry {industry_id} because it is referenced by one or more applications"
            ) from e
        raise
    return True


def update(
    conn: sqlite3.Connection,
    industry_id: int,
    industry_name: str,
) -> Industry:
    normalized_name = normalize_name(industry_name)
    existing_industry = industry_repository.find_by_name(conn, normalized_name)
    if existing_industry is not None and existing_industry.id != industry_id:
        raise ValidationError(f"Industry with name {normalized_name} already exists")
    updated_industry = industry_repository.update(conn, industry_id, normalized_name)
    if updated_industry is None:
        raise ResourceNotFoundError(f"No industry found for {industry_id}")
    return updated_industry


def normalize_name(name: str) -> str:
    normalized_name = name.strip()
    if not normalized_name:
        raise ValidationError("Industry name cannot be empty")
    return normalized_name

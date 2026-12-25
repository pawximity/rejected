import sqlite3

from rejected.models.application import Application

FIND_APPLICATION_SQL = """
    SELECT *
    FROM applications
    WHERE id = ?
"""

FIND_APPLICATIONS_BY_COMPANY_SQL = """
    SELECT *
    FROM applications
    WHERE company = ?
"""

FIND_ALL_APPLICATIONS_SQL = """
    SELECT *
    FROM applications
    ORDER BY COALESCE(applied_at, date(created_at)) DESC, id DESC
"""

INSERT_APPLICATION_SQL = """
    INSERT INTO applications (
        company, role, applied_at, resume_type_id, source, industry_id
    )
    VALUES (?, ?, ?, ?, ?, ?)
    RETURNING *
"""

UPDATE_APPLICATION_SQL = """
    UPDATE applications
    SET company = ?,
        role = ?,
        applied_at = ?,
        resume_type_id = ?,
        source = ?,
        industry_id = ?,
        updated_at = CURRENT_TIMESTAMP
    WHERE id = ?
    RETURNING *
"""

DELETE_APPLICATION_SQL = """
    DELETE FROM applications
    WHERE id = ?
"""


def find(conn: sqlite3.Connection, application_id: int) -> Application | None:
    row = conn.execute(
        FIND_APPLICATION_SQL,
        (application_id,),
    ).fetchone()
    return Application(**dict(row)) if row else None


def find_by_company(conn: sqlite3.Connection, company: str) -> list[Application]:
    rows = conn.execute(FIND_APPLICATIONS_BY_COMPANY_SQL, (company,)).fetchall()
    return [Application(**dict(row)) for row in rows]


def find_all(conn: sqlite3.Connection) -> list[Application]:
    rows = conn.execute(FIND_ALL_APPLICATIONS_SQL).fetchall()
    return [Application(**dict(row)) for row in rows]


def insert(
    conn: sqlite3.Connection,
    company: str,
    role: str,
    applied_at: str | None,
    resume_type_id: int | None,
    source: str | None,
    industry_id: int | None,
) -> Application | None:
    row = conn.execute(
        INSERT_APPLICATION_SQL,
        (company, role, applied_at, resume_type_id, source, industry_id),
    ).fetchone()
    return Application(**dict(row)) if row else None


def update(
    conn: sqlite3.Connection,
    application_id: int,
    company: str,
    role: str,
    applied_at: str | None,
    resume_type_id: int | None,
    source: str | None,
    industry_id: int | None,
) -> Application | None:
    row = conn.execute(
        UPDATE_APPLICATION_SQL,
        (
            company,
            role,
            applied_at,
            resume_type_id,
            source,
            industry_id,
            application_id,
        ),
    ).fetchone()
    return Application(**dict(row)) if row else None


def delete(conn: sqlite3.Connection, application_id: int) -> bool:
    cursor = conn.execute(
        DELETE_APPLICATION_SQL,
        (application_id,),
    )
    return cursor.rowcount > 0

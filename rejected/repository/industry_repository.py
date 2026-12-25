import sqlite3

from rejected.models.industry import Industry

FIND_INDUSTRY_SQL = """
    SELECT *
    FROM industries
    WHERE id = ?
"""

FIND_INDUSTRY_BY_NAME_SQL = """
    SELECT *
    FROM industries
    WHERE name = ?
"""

FIND_ALL_INDUSTRIES_SQL = """
    SELECT *
    FROM industries
    ORDER BY created_at DESC
"""

INSERT_INDUSTRY_SQL = """
    INSERT INTO industries (
        name
    )
    VALUES (?)
    RETURNING *
"""

UPDATE_INDUSTRY_SQL = """
    UPDATE industries
    SET name = ?,
        updated_at = CURRENT_TIMESTAMP
    WHERE id = ?
    RETURNING *
"""

DELETE_INDUSTRY_SQL = """
    DELETE FROM industries
    WHERE id = ?
"""


def find(conn: sqlite3.Connection, industry_id: int) -> Industry | None:
    row = conn.execute(FIND_INDUSTRY_SQL, (industry_id,)).fetchone()
    return Industry(**dict(row)) if row else None


def find_by_name(conn: sqlite3.Connection, name: str) -> Industry | None:
    row = conn.execute(FIND_INDUSTRY_BY_NAME_SQL, (name,)).fetchone()
    return Industry(**dict(row)) if row else None


def find_all(conn: sqlite3.Connection) -> list[Industry]:
    rows = conn.execute(FIND_ALL_INDUSTRIES_SQL).fetchall()
    return [Industry(**dict(row)) for row in rows]


def insert(conn: sqlite3.Connection, name: str) -> Industry | None:
    row = conn.execute(INSERT_INDUSTRY_SQL, (name,)).fetchone()
    return Industry(**dict(row)) if row else None


def update(
    conn: sqlite3.Connection,
    industry_id: int,
    name: str,
) -> Industry | None:
    row = conn.execute(UPDATE_INDUSTRY_SQL, (name, industry_id)).fetchone()
    return Industry(**dict(row)) if row else None


def delete(conn: sqlite3.Connection, industry_id: int) -> bool:
    cursor = conn.execute(
        DELETE_INDUSTRY_SQL,
        (industry_id,),
    )
    return cursor.rowcount > 0

import sqlite3

import pytest
from typer.testing import CliRunner

from rejected.database import migrations


@pytest.fixture
def cli_runner():
    return CliRunner()


@pytest.fixture
def db_conn():
    conn = sqlite3.connect(":memory:")
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")

    try:
        yield conn
    finally:
        conn.close()


@pytest.fixture
def migrated_db_conn(db_conn):
    migrations.migrate(db_conn)
    return db_conn


@pytest.fixture
def resume_type_id(migrated_db_conn):
    cursor = migrated_db_conn.execute(
        "INSERT INTO resume_types (name) VALUES (?)",
        ("Backend",),
    )

    return cursor.lastrowid


@pytest.fixture
def industry_id(migrated_db_conn):
    cursor = migrated_db_conn.execute(
        "INSERT INTO industries (name) VALUES (?)",
        ("Finance",),
    )

    return cursor.lastrowid


@pytest.fixture
def application_id(migrated_db_conn, resume_type_id, industry_id):
    cursor = migrated_db_conn.execute(
        """
        INSERT INTO applications (
            company,
            role,
            applied_at,
            resume_type_id,
            source,
            industry_id
        )
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        (
            "Acme",
            "Software Engineer",
            "2026-12-01",
            resume_type_id,
            "LinkedIn",
            industry_id,
        ),
    )

    return cursor.lastrowid

import sqlite3

import migrations
import pytest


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

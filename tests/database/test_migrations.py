from rejected.database import migrations


def test_initial_database_version(db_conn):
    version = db_conn.execute("PRAGMA user_version").fetchone()[0]

    assert version == 0


def test_migrate_updates_database_version(db_conn):
    migrations.migrate(db_conn)

    version = db_conn.execute("PRAGMA user_version").fetchone()[0]

    assert version == 1


def test_migrate_creates_expected_tables(db_conn):
    migrations.migrate(db_conn)

    rows = db_conn.execute(
        """
        SELECT name
        FROM sqlite_master
        WHERE type = 'table'
        """
    ).fetchall()

    tables = {row["name"] for row in rows}

    assert {
        "applications",
        "application_events",
        "resume_types",
    }.issubset(tables)


def test_migrate_is_idempotent(db_conn):
    migrations.migrate(db_conn)
    migrations.migrate(db_conn)

    version = db_conn.execute("PRAGMA user_version").fetchone()[0]

    assert version == 1


def test_migrate_preserves_existing_data(db_conn):
    migrations.migrate(db_conn)

    db_conn.execute(
        "INSERT INTO resume_types (name) VALUES (?)",
        ("Backend",),
    )
    db_conn.commit()

    migrations.migrate(db_conn)

    row = db_conn.execute("SELECT name FROM resume_types").fetchone()

    assert row["name"] == "Backend"

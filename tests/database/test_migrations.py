from importlib.resources import files

from rejected.database import migrations


def test_initial_database_version(db_conn):
    version = db_conn.execute("PRAGMA user_version").fetchone()[0]

    assert version == 0


def test_migrate_updates_database_version(db_conn):
    migrations.migrate(db_conn)

    version = db_conn.execute("PRAGMA user_version").fetchone()[0]

    assert version == 2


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

    assert version == 2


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


def test_migration_002_preserves_application_indexes(db_conn):
    initial_migration = (
        files("rejected.database")
        .joinpath("sql")
        .joinpath("001_initial.sql")
        .read_text(encoding="utf-8")
    )

    db_conn.executescript(initial_migration)
    db_conn.execute("PRAGMA user_version = 1")
    db_conn.commit()

    migrations.migrate(db_conn)

    indexes = db_conn.execute("PRAGMA index_list('applications')").fetchall()

    assert any(index["name"] == "idx_applications_resume_type" for index in indexes)

    columns = db_conn.execute(
        "PRAGMA index_info('idx_applications_resume_type')"
    ).fetchall()

    assert [column["name"] for column in columns] == ["resume_type_id"]

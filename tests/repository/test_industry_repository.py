import sqlite3

import pytest

from rejected.models.industry import Industry
from rejected.repository import industry_repository


def test_insert_returns_industry(migrated_db_conn):
    result = industry_repository.insert(
        migrated_db_conn,
        "Finance",
    )

    assert isinstance(result, Industry)
    assert result.id is not None
    assert result.name == "Finance"


def test_insert_persists_industry(migrated_db_conn):
    result = industry_repository.insert(
        migrated_db_conn,
        "Finance",
    )

    row = migrated_db_conn.execute(
        "SELECT * FROM industries WHERE id = ?",
        (result.id,),
    ).fetchone()

    assert row is not None
    assert row["name"] == "Finance"


def test_insert_rejects_duplicate_name(migrated_db_conn, industry_id):
    with pytest.raises(sqlite3.IntegrityError):
        industry_repository.insert(
            migrated_db_conn,
            "Finance",
        )


def test_find_all_returns_industries(migrated_db_conn, industry_id):
    result = industry_repository.find_all(migrated_db_conn)

    assert len(result) == 1
    assert isinstance(result[0], Industry)
    assert result[0].id == industry_id
    assert result[0].name == "Finance"


def test_find_all_returns_empty_list(migrated_db_conn):
    result = industry_repository.find_all(migrated_db_conn)

    assert result == []


def test_find_by_name_returns_industry(migrated_db_conn, industry_id):
    result = industry_repository.find_by_name(
        migrated_db_conn,
        "Finance",
    )

    assert isinstance(result, Industry)
    assert result.id == industry_id
    assert result.name == "Finance"


def test_find_by_name_returns_none_for_unknown_name(migrated_db_conn, industry_id):
    result = industry_repository.find_by_name(
        migrated_db_conn,
        "Nonexistent",
    )

    assert result is None


def test_find_by_name_returns_only_matching_industry(migrated_db_conn, industry_id):
    migrated_db_conn.execute(
        "INSERT INTO industries (name) VALUES (?)",
        ("Healthcare",),
    )

    result = industry_repository.find_by_name(
        migrated_db_conn,
        "Finance",
    )

    assert result.id == industry_id
    assert result.name == "Finance"


def test_update_returns_updated_industry(migrated_db_conn, industry_id):
    result = industry_repository.update(
        migrated_db_conn,
        industry_id,
        "Healthcare",
    )

    assert isinstance(result, Industry)
    assert result.id == industry_id
    assert result.name == "Healthcare"

    row = migrated_db_conn.execute(
        "SELECT * FROM industries WHERE id = ?",
        (industry_id,),
    ).fetchone()

    assert row["name"] == "Healthcare"


def test_update_returns_none_for_missing_industry(migrated_db_conn):
    result = industry_repository.update(
        migrated_db_conn,
        999,
        "Healthcare",
    )

    assert result is None


def test_update_rejects_duplicate_name(migrated_db_conn, industry_id):
    migrated_db_conn.execute(
        "INSERT INTO industries (name) VALUES (?)",
        ("Healthcare",),
    )

    with pytest.raises(sqlite3.IntegrityError):
        industry_repository.update(
            migrated_db_conn,
            industry_id,
            "Healthcare",
        )

    row = migrated_db_conn.execute(
        "SELECT name FROM industries WHERE id = ?",
        (industry_id,),
    ).fetchone()

    assert row["name"] == "Finance"


def test_update_accepts_unchanged_name(migrated_db_conn, industry_id):
    result = industry_repository.update(
        migrated_db_conn,
        industry_id,
        "Finance",
    )

    assert result is not None
    assert result.id == industry_id
    assert result.name == "Finance"


def test_update_preserves_unrelated_industries(migrated_db_conn, industry_id):
    cursor = migrated_db_conn.execute(
        "INSERT INTO industries (name) VALUES (?)",
        ("Cloud Infrastructure",),
    )

    other_id = cursor.lastrowid

    industry_repository.update(
        migrated_db_conn,
        industry_id,
        "Healthcare",
    )

    row = migrated_db_conn.execute(
        "SELECT name FROM industries WHERE id = ?",
        (other_id,),
    ).fetchone()

    assert row["name"] == "Cloud Infrastructure"


def test_delete_removes_industry(migrated_db_conn, industry_id):
    result = industry_repository.delete(
        migrated_db_conn,
        industry_id,
    )

    assert result is True

    row = migrated_db_conn.execute(
        "SELECT * FROM industries WHERE id = ?",
        (industry_id,),
    ).fetchone()

    assert row is None


def test_delete_returns_false_for_missing_industry(migrated_db_conn):
    result = industry_repository.delete(
        migrated_db_conn,
        999,
    )

    assert result is False


def test_delete_preserves_unrelated_industries(migrated_db_conn, industry_id):
    cursor = migrated_db_conn.execute(
        "INSERT INTO industries (name) VALUES (?)",
        ("Healthcare",),
    )

    other_id = cursor.lastrowid

    industry_repository.delete(
        migrated_db_conn,
        industry_id,
    )

    rows = migrated_db_conn.execute("SELECT id FROM industries").fetchall()

    assert len(rows) == 1
    assert rows[0]["id"] == other_id


def test_delete_rejects_referenced_industry(
    migrated_db_conn, industry_id, application_id
):
    application = migrated_db_conn.execute(
        "SELECT industry_id FROM applications WHERE id = ?",
        (application_id,),
    ).fetchone()

    assert application is not None
    assert application["industry_id"] == industry_id

    with pytest.raises(sqlite3.IntegrityError):
        industry_repository.delete(
            migrated_db_conn,
            industry_id,
        )

    row = migrated_db_conn.execute(
        "SELECT * FROM industries WHERE id = ?",
        (industry_id,),
    ).fetchone()

    assert row is not None


def test_insert_does_not_commit(migrated_db_conn):
    result = industry_repository.insert(
        migrated_db_conn,
        "Finance",
    )

    migrated_db_conn.rollback()

    row = migrated_db_conn.execute(
        "SELECT * FROM industries WHERE id = ?",
        (result.id,),
    ).fetchone()

    assert row is None


def test_update_does_not_commit(migrated_db_conn, industry_id):
    migrated_db_conn.commit()

    industry_repository.update(
        migrated_db_conn,
        industry_id,
        "Healthcare",
    )

    migrated_db_conn.rollback()

    row = migrated_db_conn.execute(
        "SELECT name FROM industries WHERE id = ?",
        (industry_id,),
    ).fetchone()

    assert row["name"] == "Finance"


def test_delete_does_not_commit(migrated_db_conn, industry_id):
    migrated_db_conn.commit()

    industry_repository.delete(
        migrated_db_conn,
        industry_id,
    )

    migrated_db_conn.rollback()

    row = migrated_db_conn.execute(
        "SELECT * FROM industries WHERE id = ?",
        (industry_id,),
    ).fetchone()

    assert row is not None
    assert row["name"] == "Finance"

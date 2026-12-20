import sqlite3

import pytest

from rejected.models.resume_type import ResumeType
from rejected.repository import resume_type_repository


def test_insert_returns_resume_type(migrated_db_conn):
    result = resume_type_repository.insert(
        migrated_db_conn,
        "Backend",
    )

    assert isinstance(result, ResumeType)
    assert result.id is not None
    assert result.name == "Backend"


def test_insert_persists_resume_type(migrated_db_conn):
    result = resume_type_repository.insert(
        migrated_db_conn,
        "Backend",
    )

    row = migrated_db_conn.execute(
        "SELECT * FROM resume_types WHERE id = ?",
        (result.id,),
    ).fetchone()

    assert row is not None
    assert row["name"] == "Backend"


def test_insert_rejects_duplicate_name(migrated_db_conn, resume_type_id):
    with pytest.raises(sqlite3.IntegrityError):
        resume_type_repository.insert(
            migrated_db_conn,
            "Backend",
        )


def test_find_all_returns_resume_types(migrated_db_conn, resume_type_id):
    result = resume_type_repository.find_all(migrated_db_conn)

    assert len(result) == 1
    assert isinstance(result[0], ResumeType)
    assert result[0].id == resume_type_id
    assert result[0].name == "Backend"


def test_find_all_returns_empty_list(migrated_db_conn):
    result = resume_type_repository.find_all(migrated_db_conn)

    assert result == []


def test_find_by_name_returns_resume_type(migrated_db_conn, resume_type_id):
    result = resume_type_repository.find_by_name(
        migrated_db_conn,
        "Backend",
    )

    assert isinstance(result, ResumeType)
    assert result.id == resume_type_id
    assert result.name == "Backend"


def test_find_by_name_returns_none_for_unknown_name(migrated_db_conn, resume_type_id):
    result = resume_type_repository.find_by_name(
        migrated_db_conn,
        "Nonexistent",
    )

    assert result is None


def test_find_by_name_returns_only_matching_resume_type(
    migrated_db_conn, resume_type_id
):
    migrated_db_conn.execute(
        "INSERT INTO resume_types (name) VALUES (?)",
        ("Data Engineering",),
    )

    result = resume_type_repository.find_by_name(
        migrated_db_conn,
        "Backend",
    )

    assert result.id == resume_type_id
    assert result.name == "Backend"


def test_update_returns_updated_resume_type(migrated_db_conn, resume_type_id):
    result = resume_type_repository.update(
        migrated_db_conn,
        resume_type_id,
        "Data Engineering",
    )

    assert isinstance(result, ResumeType)
    assert result.id == resume_type_id
    assert result.name == "Data Engineering"

    row = migrated_db_conn.execute(
        "SELECT * FROM resume_types WHERE id = ?",
        (resume_type_id,),
    ).fetchone()

    assert row["name"] == "Data Engineering"


def test_update_returns_none_for_missing_resume_type(migrated_db_conn):
    result = resume_type_repository.update(
        migrated_db_conn,
        999,
        "Data Engineering",
    )

    assert result is None


def test_update_rejects_duplicate_name(migrated_db_conn, resume_type_id):
    migrated_db_conn.execute(
        "INSERT INTO resume_types (name) VALUES (?)",
        ("Data Engineering",),
    )

    with pytest.raises(sqlite3.IntegrityError):
        resume_type_repository.update(
            migrated_db_conn,
            resume_type_id,
            "Data Engineering",
        )

    row = migrated_db_conn.execute(
        "SELECT name FROM resume_types WHERE id = ?",
        (resume_type_id,),
    ).fetchone()

    assert row["name"] == "Backend"


def test_update_accepts_unchanged_name(migrated_db_conn, resume_type_id):
    result = resume_type_repository.update(
        migrated_db_conn,
        resume_type_id,
        "Backend",
    )

    assert result is not None
    assert result.id == resume_type_id
    assert result.name == "Backend"


def test_update_preserves_unrelated_resume_types(migrated_db_conn, resume_type_id):
    cursor = migrated_db_conn.execute(
        "INSERT INTO resume_types (name) VALUES (?)",
        ("Infrastructure",),
    )

    other_id = cursor.lastrowid

    resume_type_repository.update(
        migrated_db_conn,
        resume_type_id,
        "Data Engineering",
    )

    row = migrated_db_conn.execute(
        "SELECT name FROM resume_types WHERE id = ?",
        (other_id,),
    ).fetchone()

    assert row["name"] == "Infrastructure"


def test_delete_removes_resume_type(migrated_db_conn, resume_type_id):
    result = resume_type_repository.delete(
        migrated_db_conn,
        resume_type_id,
    )

    assert result is True

    row = migrated_db_conn.execute(
        "SELECT * FROM resume_types WHERE id = ?",
        (resume_type_id,),
    ).fetchone()

    assert row is None


def test_delete_returns_false_for_missing_resume_type(migrated_db_conn):
    result = resume_type_repository.delete(
        migrated_db_conn,
        999,
    )

    assert result is False


def test_delete_preserves_unrelated_resume_types(migrated_db_conn, resume_type_id):
    cursor = migrated_db_conn.execute(
        "INSERT INTO resume_types (name) VALUES (?)",
        ("Data Engineering",),
    )

    other_id = cursor.lastrowid

    resume_type_repository.delete(
        migrated_db_conn,
        resume_type_id,
    )

    rows = migrated_db_conn.execute("SELECT id FROM resume_types").fetchall()

    assert len(rows) == 1
    assert rows[0]["id"] == other_id


def test_delete_rejects_referenced_resume_type(
    migrated_db_conn, resume_type_id, application_id
):
    with pytest.raises(sqlite3.IntegrityError):
        resume_type_repository.delete(
            migrated_db_conn,
            resume_type_id,
        )

    row = migrated_db_conn.execute(
        "SELECT * FROM resume_types WHERE id = ?",
        (resume_type_id,),
    ).fetchone()

    assert row is not None


def test_insert_does_not_commit(migrated_db_conn):
    result = resume_type_repository.insert(
        migrated_db_conn,
        "Backend",
    )

    migrated_db_conn.rollback()

    row = migrated_db_conn.execute(
        "SELECT * FROM resume_types WHERE id = ?",
        (result.id,),
    ).fetchone()

    assert row is None


def test_update_does_not_commit(migrated_db_conn, resume_type_id):
    migrated_db_conn.commit()

    resume_type_repository.update(
        migrated_db_conn,
        resume_type_id,
        "Data Engineering",
    )

    migrated_db_conn.rollback()

    row = migrated_db_conn.execute(
        "SELECT name FROM resume_types WHERE id = ?",
        (resume_type_id,),
    ).fetchone()

    assert row["name"] == "Backend"


def test_delete_does_not_commit(migrated_db_conn, resume_type_id):
    migrated_db_conn.commit()

    resume_type_repository.delete(
        migrated_db_conn,
        resume_type_id,
    )

    migrated_db_conn.rollback()

    row = migrated_db_conn.execute(
        "SELECT * FROM resume_types WHERE id = ?",
        (resume_type_id,),
    ).fetchone()

    assert row is not None
    assert row["name"] == "Backend"

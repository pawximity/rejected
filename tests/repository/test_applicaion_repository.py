import sqlite3

import pytest
from models.application import Application
from repository import application_repository


@pytest.fixture
def resume_type_id(migrated_db_conn):
    cursor = migrated_db_conn.execute(
        """
        INSERT INTO resume_types (name)
        VALUES (?)
        """,
        ("Backend",),
    )

    return cursor.lastrowid


@pytest.fixture
def application_id(migrated_db_conn, resume_type_id):
    cursor = migrated_db_conn.execute(
        """
        INSERT INTO applications (
            company,
            role,
            applied_at,
            resume_type_id,
            source
        )
        VALUES (?, ?, ?, ?, ?)
        """,
        (
            "Acme",
            "Software Engineer",
            "2026-12-09",
            resume_type_id,
            "LinkedIn",
        ),
    )

    return cursor.lastrowid


def test_insert_returns_application(migrated_db_conn, resume_type_id):
    result = application_repository.insert(
        migrated_db_conn,
        "Acme",
        "Software Engineer",
        "2026-12-09",
        resume_type_id,
        "LinkedIn",
    )

    assert isinstance(result, Application)
    assert result.id is not None
    assert result.company == "Acme"
    assert result.role == "Software Engineer"
    assert result.applied_at == "2026-12-09"
    assert result.resume_type_id == resume_type_id
    assert result.source == "LinkedIn"


def test_insert_persists_application(migrated_db_conn, resume_type_id):
    application = application_repository.insert(
        migrated_db_conn,
        "Acme",
        "Software Engineer",
        "2026-12-09",
        resume_type_id,
        "LinkedIn",
    )

    row = migrated_db_conn.execute(
        "SELECT * FROM applications WHERE id = ?",
        (application.id,),
    ).fetchone()

    assert row is not None
    assert row["company"] == "Acme"
    assert row["role"] == "Software Engineer"
    assert row["resume_type_id"] == resume_type_id


def test_insert_rejects_invalid_resume_type(migrated_db_conn):
    with pytest.raises(sqlite3.IntegrityError):
        application_repository.insert(
            migrated_db_conn,
            "Acme",
            "Software Engineer",
            "2026-12-09",
            999,
            "LinkedIn",
        )


def test_find_returns_application(migrated_db_conn, application_id):
    result = application_repository.find(migrated_db_conn, application_id)

    assert isinstance(result, Application)
    assert result.id == application_id
    assert result.company == "Acme"
    assert result.role == "Software Engineer"


def test_find_returns_none_for_missing_application(migrated_db_conn):
    result = application_repository.find(migrated_db_conn, 999)

    assert result is None


def test_find_all_returns_applications(migrated_db_conn, application_id):
    result = application_repository.find_all(migrated_db_conn)

    assert len(result) == 1
    assert result[0].id == application_id


def test_find_all_returns_empty_list(migrated_db_conn):
    result = application_repository.find_all(migrated_db_conn)

    assert result == []


def test_find_by_company_returns_matching_applications(
    migrated_db_conn, resume_type_id
):
    migrated_db_conn.executemany(
        """
        INSERT INTO applications (
            company,
            role,
            applied_at,
            resume_type_id
        )
        VALUES (?, ?, ?, ?)
        """,
        [
            (
                "Acme",
                "Software Engineer",
                "2026-12-01",
                resume_type_id,
            ),
            (
                "Acme",
                "Data Engineer",
                "2026-12-02",
                resume_type_id,
            ),
            (
                "Example Corp",
                "Backend Engineer",
                "2026-12-03",
                resume_type_id,
            ),
        ],
    )

    result = application_repository.find_by_company(migrated_db_conn, "Acme")

    assert len(result) == 2
    assert all(app.company == "Acme" for app in result)
    assert {app.role for app in result} == {
        "Software Engineer",
        "Data Engineer",
    }


def test_find_by_company_returns_empty_list(migrated_db_conn):
    result = application_repository.find_by_company(
        migrated_db_conn, "Nonexistent Company"
    )

    assert result == []


def test_update_returns_updated_application(
    migrated_db_conn, application_id, resume_type_id
):
    result = application_repository.update(
        migrated_db_conn,
        application_id,
        "Acme Technologies",
        "Senior Software Engineer",
        "2026-12-10",
        resume_type_id,
        "Referral",
    )

    assert isinstance(result, Application)
    assert result.id == application_id
    assert result.company == "Acme Technologies"
    assert result.role == "Senior Software Engineer"
    assert result.applied_at == "2026-12-10"
    assert result.source == "Referral"

    row = migrated_db_conn.execute(
        "SELECT * FROM applications WHERE id = ?",
        (application_id,),
    ).fetchone()

    assert row["company"] == "Acme Technologies"
    assert row["role"] == "Senior Software Engineer"
    assert row["applied_at"] == "2026-12-10"
    assert row["source"] == "Referral"


def test_update_returns_none_for_missing_application(migrated_db_conn, resume_type_id):
    result = application_repository.update(
        migrated_db_conn,
        999,
        "Acme",
        "Software Engineer",
        "2026-12-09",
        resume_type_id,
        "LinkedIn",
    )

    assert result is None


def test_delete_removes_application(migrated_db_conn, application_id):
    result = application_repository.delete(migrated_db_conn, application_id)

    assert result is True

    row = migrated_db_conn.execute(
        "SELECT * FROM applications WHERE id = ?",
        (application_id,),
    ).fetchone()

    assert row is None


def test_delete_returns_false_for_missing_application(migrated_db_conn):
    result = application_repository.delete(migrated_db_conn, 999)

    assert result is False


def test_insert_does_not_commit(migrated_db_conn, resume_type_id):
    migrated_db_conn.commit()

    application = application_repository.insert(
        migrated_db_conn,
        "Acme",
        "Software Engineer",
        "2026-12-09",
        resume_type_id,
        "LinkedIn",
    )

    migrated_db_conn.rollback()

    row = migrated_db_conn.execute(
        "SELECT * FROM applications WHERE id = ?",
        (application.id,),
    ).fetchone()

    assert row is None

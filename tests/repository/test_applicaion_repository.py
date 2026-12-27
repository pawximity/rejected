import sqlite3

import pytest

from rejected.models.application import Application
from rejected.repository import application_repository


def test_insert_returns_application(migrated_db_conn, resume_type_id, industry_id):
    result = application_repository.insert(
        migrated_db_conn,
        "Acme",
        "Software Engineer",
        "2026-12-09",
        resume_type_id,
        "LinkedIn",
        industry_id,
    )

    assert isinstance(result, Application)
    assert result.id is not None
    assert result.company == "Acme"
    assert result.role == "Software Engineer"
    assert result.applied_at == "2026-12-09"
    assert result.resume_type_id == resume_type_id
    assert result.source == "LinkedIn"
    assert result.industry_id == industry_id


def test_insert_persists_application(migrated_db_conn, resume_type_id, industry_id):
    application = application_repository.insert(
        migrated_db_conn,
        "Acme",
        "Software Engineer",
        "2026-12-09",
        resume_type_id,
        "LinkedIn",
        industry_id,
    )

    row = migrated_db_conn.execute(
        "SELECT * FROM applications WHERE id = ?",
        (application.id,),
    ).fetchone()

    assert row is not None
    assert row["company"] == "Acme"
    assert row["role"] == "Software Engineer"
    assert row["resume_type_id"] == resume_type_id
    assert row["industry_id"] == industry_id


def test_insert_rejects_invalid_resume_type(migrated_db_conn):
    with pytest.raises(sqlite3.IntegrityError):
        application_repository.insert(
            migrated_db_conn,
            "Acme",
            "Software Engineer",
            "2026-12-09",
            999,
            "LinkedIn",
            999,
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
    migrated_db_conn,
    application_id,
    resume_type_id,
    industry_id,
):
    result = application_repository.update(
        migrated_db_conn,
        application_id,
        "Acme Technologies",
        "Senior Software Engineer",
        "2026-12-10",
        resume_type_id,
        "Referral",
        industry_id,
    )

    assert isinstance(result, Application)
    assert result.id == application_id
    assert result.company == "Acme Technologies"
    assert result.role == "Senior Software Engineer"
    assert result.applied_at == "2026-12-10"
    assert result.source == "Referral"
    assert result.industry_id == industry_id

    row = migrated_db_conn.execute(
        "SELECT * FROM applications WHERE id = ?",
        (application_id,),
    ).fetchone()

    assert row["company"] == "Acme Technologies"
    assert row["role"] == "Senior Software Engineer"
    assert row["applied_at"] == "2026-12-10"
    assert row["source"] == "Referral"
    assert row["industry_id"] == industry_id


def test_update_returns_none_for_missing_application(
    migrated_db_conn, resume_type_id, industry_id
):
    result = application_repository.update(
        migrated_db_conn,
        999,
        "Acme",
        "Software Engineer",
        "2026-12-09",
        resume_type_id,
        "LinkedIn",
        industry_id,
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


def test_insert_does_not_commit(migrated_db_conn, resume_type_id, industry_id):
    migrated_db_conn.commit()

    application = application_repository.insert(
        migrated_db_conn,
        "Acme",
        "Software Engineer",
        "2026-12-09",
        resume_type_id,
        "LinkedIn",
        industry_id,
    )

    migrated_db_conn.rollback()

    row = migrated_db_conn.execute(
        "SELECT * FROM applications WHERE id = ?",
        (application.id,),
    ).fetchone()

    assert row is None


def test_insert_application_with_null_applied_at(
    migrated_db_conn, resume_type_id, industry_id
):
    application = application_repository.insert(
        migrated_db_conn,
        "Acme",
        "Software Engineer",
        None,
        resume_type_id,
        "LinkedIn",
        industry_id,
    )

    assert application is not None
    assert application.id is not None
    assert application.applied_at is None

    row = migrated_db_conn.execute(
        "SELECT applied_at FROM applications WHERE id = ?",
        (application.id,),
    ).fetchone()

    assert row is not None
    assert row["applied_at"] is None


def test_find_all_orders_by_applied_at_desc_then_id_desc(
    migrated_db_conn, resume_type_id
):
    migrated_db_conn.executemany(
        """
        INSERT INTO applications (
            company,
            role,
            applied_at,
            resume_type_id,
            source,
            created_at,
            updated_at
        )
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        [
            (
                "A",
                "Role A",
                "2026-01-10",
                resume_type_id,
                "other",
                "2026-01-10 10:00:00",
                "2026-01-10 10:00:00",
            ),
            (
                "B",
                "Role B",
                "2026-03-01",
                resume_type_id,
                "other",
                "2026-03-01 10:00:00",
                "2026-03-01 10:00:00",
            ),
            (
                "C",
                "Role C",
                "2026-02-15",
                resume_type_id,
                "other",
                "2026-02-15 10:00:00",
                "2026-02-15 10:00:00",
            ),
            (
                "D",
                "Role D",
                None,
                resume_type_id,
                "other",
                "2026-04-01 10:00:00",
                "2026-04-01 10:00:00",
            ),
            (
                "E",
                "Role E",
                None,
                resume_type_id,
                "other",
                "2025-12-01 10:00:00",
                "2025-12-01 10:00:00",
            ),
        ],
    )

    result = application_repository.find_all(migrated_db_conn)

    assert [app.company for app in result] == ["D", "B", "C", "A", "E"]


def test_find_all_orders_by_id_desc_when_sort_key_ties(
    migrated_db_conn, resume_type_id
):
    migrated_db_conn.executemany(
        """
        INSERT INTO applications (
            company,
            role,
            applied_at,
            resume_type_id,
            source,
            created_at,
            updated_at
        )
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        [
            (
                "First",
                "Role",
                "2026-02-01",
                resume_type_id,
                "other",
                "2026-02-01 10:00:00",
                "2026-02-01 10:00:00",
            ),
            (
                "Second",
                "Role",
                "2026-02-01",
                resume_type_id,
                "other",
                "2026-02-01 10:00:00",
                "2026-02-01 10:00:00",
            ),
            (
                "Third",
                "Role",
                "2026-02-01",
                resume_type_id,
                "other",
                "2026-02-01 10:00:00",
                "2026-02-01 10:00:00",
            ),
        ],
    )

    result = application_repository.find_all(migrated_db_conn)

    # same applied_at => tie broken by id DESC (most recently inserted first)
    assert [app.company for app in result] == ["Third", "Second", "First"]


def test_update_application_with_null_applied_at(
    migrated_db_conn, resume_type_id, industry_id
):
    application = application_repository.insert(
        migrated_db_conn,
        "Acme",
        "Software Engineer",
        "2026-12-20",
        resume_type_id,
        "LinkedIn",
        industry_id,
    )
    assert application is not None
    assert application.applied_at is not None

    updated_application = application_repository.update(
        migrated_db_conn,
        application.id,
        "Acme",
        "Software Engineer",
        None,
        resume_type_id,
        "LinkedIn",
        industry_id,
    )

    assert updated_application is not None
    assert updated_application.id == application.id
    assert updated_application.applied_at is None

    row = migrated_db_conn.execute(
        "SELECT applied_at FROM applications WHERE id = ?",
        (application.id,),
    ).fetchone()

    assert row is not None
    assert row["applied_at"] is None


def test_delete_cascades_to_application_events(migrated_db_conn, application_id):
    migrated_db_conn.executemany(
        """
        INSERT INTO application_events (
            application_id, event_type, occurred_at
        )
        VALUES (?, ?, ?)
        """,
        [
            (application_id, "SUBMITTED", "2026-12-20"),
            (application_id, "REJECTED", "2026-12-21"),
        ],
    )

    result = application_repository.delete(migrated_db_conn, application_id)

    events = migrated_db_conn.execute(
        "SELECT * FROM application_events WHERE application_id = ?",
        (application_id,),
    ).fetchall()

    assert result is True
    assert events == []


def test_delete_preserves_unrelated_application_events(
    migrated_db_conn, application_id
):
    cursor = migrated_db_conn.execute(
        """
        INSERT INTO applications (company, role, applied_at)
        VALUES (?, ?, ?)
        """,
        ("Example Corp", "Data Engineer", "2026-12-20"),
    )

    other_application_id = cursor.lastrowid

    migrated_db_conn.executemany(
        """
        INSERT INTO application_events (
            application_id, event_type, occurred_at
        )
        VALUES (?, ?, ?)
        """,
        [
            (application_id, "SUBMITTED", "2026-12-20"),
            (other_application_id, "SUBMITTED", "2026-12-20"),
        ],
    )

    result = application_repository.delete(migrated_db_conn, application_id)

    events = migrated_db_conn.execute("SELECT * FROM application_events").fetchall()

    assert result is True
    assert len(events) == 1
    assert events[0]["application_id"] == other_application_id


def test_delete_cascade_does_not_commit(migrated_db_conn, application_id):
    cursor = migrated_db_conn.execute(
        """
        INSERT INTO application_events (
            application_id, event_type, occurred_at
        )
        VALUES (?, ?, ?)
        """,
        (application_id, "SUBMITTED", "2026-12-20"),
    )

    event_id = cursor.lastrowid

    migrated_db_conn.commit()

    result = application_repository.delete(migrated_db_conn, application_id)

    assert result is True

    event = migrated_db_conn.execute(
        "SELECT * FROM application_events WHERE id = ?",
        (event_id,),
    ).fetchone()

    assert event is None

    migrated_db_conn.rollback()

    application = migrated_db_conn.execute(
        "SELECT * FROM applications WHERE id = ?",
        (application_id,),
    ).fetchone()

    event = migrated_db_conn.execute(
        "SELECT * FROM application_events WHERE id = ?",
        (event_id,),
    ).fetchone()

    assert application is not None
    assert event is not None
    assert event["application_id"] == application_id

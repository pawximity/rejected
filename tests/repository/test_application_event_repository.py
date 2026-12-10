import sqlite3

import pytest
from models.application_event import ApplicationEvent
from models.application_event_types import ApplicationEventType
from repository import application_event_repository


@pytest.fixture
def resume_type_id(migrated_db_conn):
    cursor = migrated_db_conn.execute(
        "INSERT INTO resume_types (name) VALUES (?)",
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
            "2026-12-01",
            resume_type_id,
            "LinkedIn",
        ),
    )

    return cursor.lastrowid


@pytest.fixture
def application_event_id(migrated_db_conn, application_id):
    cursor = migrated_db_conn.execute(
        """
        INSERT INTO application_events (
            application_id,
            event_type,
            occurred_at,
            notes
        )
        VALUES (?, ?, ?, ?)
        """,
        (
            application_id,
            ApplicationEventType.RECRUITER_RESPONSE.value,
            "2026-12-02",
            "Recruiter reached out",
        ),
    )

    return cursor.lastrowid


@pytest.fixture
def multiple_applications(migrated_db_conn, resume_type_id):
    applications = [
        ("Acme", "Software Engineer"),
        ("Acme", "Data Engineer"),
        ("Example Corp", "Backend Engineer"),
    ]

    application_ids = []

    for company, role in applications:
        cursor = migrated_db_conn.execute(
            """
            INSERT INTO applications (
                company,
                role,
                applied_at,
                resume_type_id
            )
            VALUES (?, ?, ?, ?)
            """,
            (company, role, "2026-12-01", resume_type_id),
        )

        application_ids.append(cursor.lastrowid)

    return application_ids


@pytest.fixture
def multiple_application_events(migrated_db_conn, multiple_applications):
    first_id, second_id, third_id = multiple_applications

    migrated_db_conn.executemany(
        """
        INSERT INTO application_events (
            application_id,
            event_type,
            occurred_at
        )
        VALUES (?, ?, ?)
        """,
        [
            (
                first_id,
                ApplicationEventType.RECRUITER_RESPONSE.value,
                "2026-12-02",
            ),
            (
                first_id,
                ApplicationEventType.INTERVIEW_SCHEDULED.value,
                "2026-12-03",
            ),
            (
                second_id,
                ApplicationEventType.REJECTED.value,
                "2026-12-04",
            ),
            (
                third_id,
                ApplicationEventType.RECRUITER_RESPONSE.value,
                "2026-12-05",
            ),
        ],
    )

    return multiple_applications


def test_insert_returns_application_event(migrated_db_conn, application_id):
    result = application_event_repository.insert(
        migrated_db_conn,
        application_id,
        ApplicationEventType.RECRUITER_RESPONSE.value,
        "2026-12-02",
        "Recruiter reached out",
    )

    assert isinstance(result, ApplicationEvent)
    assert result.id is not None
    assert result.application_id == application_id
    assert result.event_type == ApplicationEventType.RECRUITER_RESPONSE.value
    assert result.occurred_at == "2026-12-02"
    assert result.notes == "Recruiter reached out"


def test_insert_persists_application_event(migrated_db_conn, application_id):
    result = application_event_repository.insert(
        migrated_db_conn,
        application_id,
        ApplicationEventType.RECRUITER_RESPONSE.value,
        "2026-12-02",
        "Recruiter reached out",
    )

    row = migrated_db_conn.execute(
        "SELECT * FROM application_events WHERE id = ?",
        (result.id,),
    ).fetchone()

    assert row is not None
    assert row["application_id"] == application_id
    assert row["event_type"] == ApplicationEventType.RECRUITER_RESPONSE.value
    assert row["occurred_at"] == "2026-12-02"
    assert row["notes"] == "Recruiter reached out"


def test_insert_accepts_null_notes(migrated_db_conn, application_id):
    result = application_event_repository.insert(
        migrated_db_conn,
        application_id,
        ApplicationEventType.REJECTED.value,
        "2026-12-03",
        None,
    )

    assert result is not None
    assert result.notes is None


def test_insert_rejects_invalid_application_id(migrated_db_conn):
    with pytest.raises(sqlite3.IntegrityError):
        application_event_repository.insert(
            migrated_db_conn,
            999,
            ApplicationEventType.REJECTED.value,
            "2026-12-03",
            None,
        )


@pytest.mark.parametrize("event_type", list(ApplicationEventType))
def test_insert_accepts_valid_event_type(migrated_db_conn, application_id, event_type):
    result = application_event_repository.insert(
        migrated_db_conn,
        application_id,
        event_type.value,
        "2026-12-03",
        None,
    )

    assert result.event_type == event_type.value


def test_find_all_returns_application_events(migrated_db_conn, application_event_id):
    result = application_event_repository.find_all(migrated_db_conn)

    assert len(result) == 1
    assert isinstance(result[0], ApplicationEvent)
    assert result[0].id == application_event_id


def test_find_all_returns_empty_list(migrated_db_conn):
    result = application_event_repository.find_all(migrated_db_conn)

    assert result == []


def test_find_all_returns_multiple_events(migrated_db_conn, application_id):
    migrated_db_conn.executemany(
        """
        INSERT INTO application_events (
            application_id,
            event_type,
            occurred_at
        )
        VALUES (?, ?, ?)
        """,
        [
            (
                application_id,
                ApplicationEventType.RECRUITER_RESPONSE.value,
                "2026-12-02",
            ),
            (
                application_id,
                ApplicationEventType.INTERVIEW_SCHEDULED.value,
                "2026-12-03",
            ),
            (
                application_id,
                ApplicationEventType.REJECTED.value,
                "2026-12-04",
            ),
        ],
    )

    result = application_event_repository.find_all(migrated_db_conn)

    assert len(result) == 3
    assert {event.event_type for event in result} == {
        ApplicationEventType.RECRUITER_RESPONSE.value,
        ApplicationEventType.INTERVIEW_SCHEDULED.value,
        ApplicationEventType.REJECTED.value,
    }


def test_find_by_company_returns_matching_events(
    migrated_db_conn, multiple_application_events
):
    first_id, second_id, third_id = multiple_application_events

    result = application_event_repository.find_by_company(migrated_db_conn, "Acme")

    assert len(result) == 3

    assert {event.application_id for event in result} == {
        first_id,
        second_id,
    }

    assert all(event.application_id != third_id for event in result)


def test_find_by_company_returns_empty_list_for_unknown_company(
    migrated_db_conn, multiple_application_events
):
    result = application_event_repository.find_by_company(
        migrated_db_conn, "Nonexistent Company"
    )

    assert result == []


def test_find_by_company_returns_empty_list_when_no_events(
    migrated_db_conn, application_id
):
    result = application_event_repository.find_by_company(migrated_db_conn, "Acme")

    assert result == []


def test_delete_removes_application_event(migrated_db_conn, application_event_id):
    result = application_event_repository.delete(migrated_db_conn, application_event_id)

    assert result is True

    row = migrated_db_conn.execute(
        "SELECT * FROM application_events WHERE id = ?",
        (application_event_id,),
    ).fetchone()

    assert row is None


def test_delete_returns_false_for_missing_event(migrated_db_conn):
    result = application_event_repository.delete(migrated_db_conn, 999)

    assert result is False


def test_delete_preserves_parent_application(
    migrated_db_conn, application_event_id, application_id
):
    application_event_repository.delete(migrated_db_conn, application_event_id)

    row = migrated_db_conn.execute(
        "SELECT * FROM applications WHERE id = ?",
        (application_id,),
    ).fetchone()

    assert row is not None


def test_delete_by_application_id_removes_matching_events(
    migrated_db_conn, multiple_application_events
):
    first_id, second_id, third_id = multiple_application_events

    application_event_repository.delete_by_application_id(migrated_db_conn, first_id)

    rows = migrated_db_conn.execute(
        """
        SELECT application_id
        FROM application_events
        """
    ).fetchall()

    assert len(rows) == 2
    assert {row["application_id"] for row in rows} == {
        second_id,
        third_id,
    }


def test_delete_by_application_id_preserves_unrelated_events(
    migrated_db_conn, multiple_application_events
):
    application_event_repository.delete_by_application_id(migrated_db_conn, 999)

    count = migrated_db_conn.execute(
        "SELECT COUNT(*) FROM application_events"
    ).fetchone()[0]

    assert count == 4


def test_insert_does_not_commit(migrated_db_conn, application_id):
    migrated_db_conn.commit()

    event = application_event_repository.insert(
        migrated_db_conn,
        application_id,
        ApplicationEventType.REJECTED.value,
        "2026-12-03",
        None,
    )

    migrated_db_conn.rollback()

    row = migrated_db_conn.execute(
        "SELECT * FROM application_events WHERE id = ?",
        (event.id,),
    ).fetchone()

    assert row is None


def test_delete_does_not_commit(migrated_db_conn, application_event_id):
    migrated_db_conn.commit()

    application_event_repository.delete(migrated_db_conn, application_event_id)

    migrated_db_conn.rollback()

    row = migrated_db_conn.execute(
        "SELECT * FROM application_events WHERE id = ?",
        (application_event_id,),
    ).fetchone()

    assert row is not None


def test_delete_by_application_id_does_not_commit(
    migrated_db_conn, multiple_application_events
):
    first_id, _, _ = multiple_application_events

    migrated_db_conn.commit()

    application_event_repository.delete_by_application_id(migrated_db_conn, first_id)

    migrated_db_conn.rollback()

    count = migrated_db_conn.execute(
        """
        SELECT COUNT(*)
        FROM application_events
        WHERE application_id = ?
        """,
        (first_id,),
    ).fetchone()[0]

    assert count == 2

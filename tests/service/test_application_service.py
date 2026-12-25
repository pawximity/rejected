import sqlite3
from unittest.mock import Mock, patch

import pytest

from rejected.exceptions import ResourceNotFoundError, ValidationError
from rejected.models.application import Application
from rejected.service import application_service


@pytest.fixture
def conn():
    return Mock(spec=sqlite3.Connection)


@pytest.fixture
def application():
    return Mock(spec=Application)


@pytest.fixture
def resume_type():
    return Mock(id=1)


@pytest.fixture
def industry():
    return Mock(id=1)


def test_list_returns_applications(conn, application):
    with patch.object(
        application_service.application_repository,
        "find_all",
        return_value=[application],
    ) as find_all:
        result = application_service.list_all(conn)

    assert result == [application]
    find_all.assert_called_once_with(conn)


def test_list_raises_when_no_applications_found(conn):
    with patch.object(
        application_service.application_repository,
        "find_all",
        return_value=[],
    ) as find_all:
        result = application_service.list_all(conn)
        assert result == []
        find_all.assert_called_once_with(conn)


def test_list_by_company_returns_applications(conn, application):
    with patch.object(
        application_service.application_repository,
        "find_by_company",
        return_value=[application],
    ) as find_by_company:
        result = application_service.list_by_company(conn, "Oracle")

    assert result == [application]
    find_by_company.assert_called_once_with(conn, "Oracle")


def test_list_by_company_raises_when_no_applications_found(conn):
    with patch.object(
        application_service.application_repository,
        "find_by_company",
        return_value=[],
    ) as find_by_company:
        result = application_service.list_by_company(conn, "Oracle")

        assert result == []
        find_by_company.assert_called_once_with(conn, "Oracle")


def test_create_returns_application(conn, application, resume_type, industry):
    with (
        patch.object(
            application_service.resume_type_repository,
            "find_by_name",
            return_value=resume_type,
        ) as find_resume_by_name,
        patch.object(
            application_service.application_repository,
            "insert",
            return_value=application,
        ) as insert,
        patch.object(
            application_service.industry_repository,
            "find_by_name",
            return_value=industry,
        ) as find_industry_by_name,
    ):
        result = application_service.create(
            conn,
            company="Oracle",
            role="Software Engineer",
            applied_at="1/5/2026",
            resume_type_name="Backend",
            source="LinkedIn",
            industry_name="Finance",
        )

    assert result is application

    find_resume_by_name.assert_called_once_with(conn, "Backend")
    find_industry_by_name.assert_called_once_with(conn, "Finance")

    insert.assert_called_once_with(
        conn,
        "Oracle",
        "Software Engineer",
        "2026-01-05",
        resume_type.id,
        "LinkedIn",
        industry.id,
    )


def test_create_raises_when_resume_type_not_found(conn):
    with (
        patch.object(
            application_service.resume_type_repository,
            "find_by_name",
            return_value=None,
        ),
        patch.object(
            application_service.application_repository,
            "insert",
        ) as insert,
        patch.object(
            application_service.industry_repository,
            "find_by_name",
        ) as find_industry_by_name,
    ):
        with pytest.raises(
            ResourceNotFoundError,
            match="Resume type not found: Backend",
        ):
            application_service.create(
                conn,
                company="Oracle",
                role="Software Engineer",
                applied_at="01/05/2026",
                resume_type_name="Backend",
                source="LinkedIn",
                industry_name="Finance",
            )

    insert.assert_not_called()
    find_industry_by_name.assert_not_called()


def test_create_raises_for_invalid_date(conn):
    with (
        patch.object(
            application_service.resume_type_repository,
            "find_by_name",
        ) as find_resume_by_name,
        patch.object(
            application_service.application_repository,
            "insert",
        ) as insert,
        patch.object(
            application_service.industry_repository,
            "find_by_name",
        ) as find_industry_by_name,
    ):
        with pytest.raises(ValidationError):
            application_service.create(
                conn,
                company="Oracle",
                role="Software Engineer",
                applied_at="invalid",
                resume_type_name="Backend",
                source="LinkedIn",
                industry_name="Finance",
            )

    find_resume_by_name.assert_not_called()
    find_industry_by_name.assert_not_called()
    insert.assert_not_called()


def test_create_raises_when_insert_returns_none(conn, resume_type, industry):
    with (
        patch.object(
            application_service.resume_type_repository,
            "find_by_name",
            return_value=resume_type,
        ),
        patch.object(
            application_service.application_repository,
            "insert",
            return_value=None,
        ),
        patch.object(
            application_service.industry_repository,
            "find_by_name",
            return_value=industry,
        ),
    ):
        with pytest.raises(
            RuntimeError,
            match="Failed to create application",
        ):
            application_service.create(
                conn,
                company="Oracle",
                role="Software Engineer",
                applied_at="01/05/2026",
                resume_type_name="Backend",
                source="LinkedIn",
                industry_name="Finance",
            )


def test_update_returns_application(conn, application, resume_type, industry):
    with (
        patch.object(
            application_service.resume_type_repository,
            "find_by_name",
            return_value=resume_type,
        ) as find_resume_by_name,
        patch.object(
            application_service.application_repository,
            "update",
            return_value=application,
        ) as update,
        patch.object(
            application_service.industry_repository,
            "find_by_name",
            return_value=industry,
        ) as find_industry_by_name,
    ):
        result = application_service.update(
            conn,
            application_id=42,
            company="Oracle",
            role="Backend Engineer",
            applied_at="1/5/2026",
            resume_type_name="Backend",
            source="LinkedIn",
            industry_name="Finance",
        )

    assert result is application

    find_resume_by_name.assert_called_once_with(conn, "Backend")
    find_industry_by_name.assert_called_once_with(conn, "Finance")

    update.assert_called_once_with(
        conn,
        42,
        "Oracle",
        "Backend Engineer",
        "2026-01-05",
        resume_type.id,
        "LinkedIn",
        industry.id,
    )


def test_update_raises_when_update_returns_none(conn, resume_type, industry):
    with (
        patch.object(
            application_service.resume_type_repository,
            "find_by_name",
            return_value=resume_type,
        ),
        patch.object(
            application_service.application_repository,
            "update",
            return_value=None,
        ),
        patch.object(
            application_service.industry_repository,
            "find_by_name",
            return_value=industry,
        ),
    ):
        with pytest.raises(
            ResourceNotFoundError,
            match="No application found for 42",
        ):
            application_service.update(
                conn,
                application_id=42,
                company="Oracle",
                role="Backend Engineer",
                applied_at="01/05/2026",
                resume_type_name="Backend",
                source="LinkedIn",
                industry_name="Finance",
            )


def test_remove_deletes_application_and_events(conn):
    with (
        patch.object(
            application_service.application_event_repository,
            "delete_by_application_id",
        ) as delete_events,
        patch.object(
            application_service.application_repository,
            "delete",
            return_value=True,
        ) as delete_application,
    ):
        result = application_service.remove(conn, 42)

    assert result is True

    delete_events.assert_called_once_with(conn, 42)
    delete_application.assert_called_once_with(conn, 42)


def test_remove_raises_when_application_not_found(conn):
    with (
        patch.object(
            application_service.application_event_repository,
            "delete_by_application_id",
        ),
        patch.object(
            application_service.application_repository,
            "delete",
            return_value=False,
        ),
    ):
        with pytest.raises(
            ResourceNotFoundError,
            match="No application found for 42",
        ):
            application_service.remove(conn, 42)


def test_remove_does_not_delete_application_when_event_deletion_fails(conn):
    with (
        patch.object(
            application_service.application_event_repository,
            "delete_by_application_id",
            side_effect=sqlite3.OperationalError("Database error"),
        ),
        patch.object(
            application_service.application_repository,
            "delete",
        ) as delete_application,
    ):
        with pytest.raises(sqlite3.OperationalError):
            application_service.remove(conn, 42)

    delete_application.assert_not_called()


def test_create_application_with_null_applied_at(
    conn, application, resume_type, industry
):
    application.applied_at = None
    resume_type.id = 1

    with (
        patch.object(application_service, "normalize_date") as normalize_date,
        patch.object(
            application_service.resume_type_repository,
            "find_by_name",
            return_value=resume_type,
        ) as find_resume_by_name,
        patch.object(
            application_service.application_repository,
            "insert",
            return_value=application,
        ) as insert,
        patch.object(
            application_service.industry_repository,
            "find_by_name",
            return_value=industry,
        ) as find_industry_by_name,
    ):
        result = application_service.create(
            conn, "Acme", "Software Engineer", None, "Backend", "LinkedIn", "Finance"
        )

        assert result == application
        assert result.applied_at is None

        normalize_date.assert_not_called()
        find_resume_by_name.assert_called_once_with(conn, "Backend")
        find_industry_by_name.assert_called_once_with(conn, "Finance")

        insert.assert_called_once_with(
            conn,
            "Acme",
            "Software Engineer",
            None,
            resume_type.id,
            "LinkedIn",
            industry.id,
        )


def test_update_application_with_null_applied_at(
    conn, application, resume_type, industry
):
    resume_type.id = 1
    application.applied_at = None

    with (
        patch.object(application_service, "normalize_date") as normalize_date,
        patch.object(
            application_service.resume_type_repository,
            "find_by_name",
            return_value=resume_type,
        ) as find_resume_by_name,
        patch.object(
            application_service.application_repository,
            "update",
            return_value=application,
        ) as update,
        patch.object(
            application_service.industry_repository,
            "find_by_name",
            return_value=industry,
        ) as find_industry_by_name,
    ):
        result = application_service.update(
            conn,
            1,
            "Acme",
            "Software Engineer",
            None,
            "Backend",
            "LinkedIn",
            "Finance",
        )

        assert result == application
        assert result.applied_at is None

        normalize_date.assert_not_called()
        find_resume_by_name.assert_called_once_with(conn, "Backend")
        find_industry_by_name.assert_called_once_with(conn, "Finance")

        update.assert_called_once_with(
            conn,
            1,
            "Acme",
            "Software Engineer",
            None,
            resume_type.id,
            "LinkedIn",
            industry.id,
        )

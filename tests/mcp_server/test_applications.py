from unittest.mock import patch

import pytest
from mcp.server.mcpserver.exceptions import ToolError

from rejected.exceptions import ResourceNotFoundError, ValidationError
from rejected.mcp_server import applications
from rejected.models.application import Application


@pytest.fixture
def application():
    return Application(
        id=1,
        company="Acme",
        role="Software Engineer",
        applied_at="2026-12-20",
        resume_type_id=1,
        source="LinkedIn",
        created_at="2026-12-20",
        updated_at="2026-12-20",
        industry_id=1,
    )


def test_add_application(db_conn, application):
    with (
        patch.object(applications, "transaction") as transaction,
        patch.object(
            applications.application_service,
            "create",
            return_value=application,
        ) as create,
    ):
        transaction.return_value.__enter__.return_value = db_conn

        result = applications.add(
            company="Acme",
            role="Software Engineer",
            applied_at="12/20/2026",
            resume_type="Backend",
            source="LinkedIn",
            industry="Finance",
        )

        assert result == application

        transaction.assert_called_once_with()

        create.assert_called_once_with(
            db_conn,
            "Acme",
            "Software Engineer",
            "12/20/2026",
            "Backend",
            "LinkedIn",
            "Finance",
        )


def test_add_application_default_source(db_conn, application):
    application.source = "other"

    with (
        patch.object(applications, "transaction") as transaction,
        patch.object(
            applications.application_service,
            "create",
            return_value=application,
        ) as create,
    ):
        transaction.return_value.__enter__.return_value = db_conn

        result = applications.add(
            company="Acme",
            role="Software Engineer",
            applied_at="12/20/2026",
            resume_type="Backend",
            industry="Finance",
        )

        assert result == application

        create.assert_called_once_with(
            db_conn,
            "Acme",
            "Software Engineer",
            "12/20/2026",
            "Backend",
            "other",
            "Finance",
        )


@pytest.mark.parametrize(
    "exception",
    [
        ResourceNotFoundError("Resume type not found"),
        ValidationError("Invalid application date"),
    ],
)
def test_add_application_service_error(db_conn, exception):
    with (
        patch.object(applications, "transaction") as transaction,
        patch.object(
            applications.application_service,
            "create",
            side_effect=exception,
        ),
    ):
        transaction.return_value.__enter__.return_value = db_conn

        with pytest.raises(ToolError) as exc_info:
            applications.add(
                company="Acme",
                role="Software Engineer",
                applied_at="12/20/2026",
                resume_type="Backend",
            )

        assert str(exc_info.value) == str(exception)


def test_add_application_unexpected_error(db_conn):
    with (
        patch.object(applications, "transaction") as transaction,
        patch.object(
            applications.application_service,
            "create",
            side_effect=RuntimeError("Unexpected database error"),
        ),
    ):
        transaction.return_value.__enter__.return_value = db_conn

        with pytest.raises(ToolError) as exc_info:
            applications.add(
                company="Acme",
                role="Software Engineer",
                applied_at="12/20/2026",
                resume_type="Backend",
            )

        assert str(exc_info.value) == "Unable to create application."


def test_list_applications(db_conn, application):
    with (
        patch.object(applications, "transaction") as transaction,
        patch.object(
            applications.application_service,
            "list_all",
            return_value=[application],
        ) as list_all,
    ):
        transaction.return_value.__enter__.return_value = db_conn

        result = applications.list()

        assert result == [application]

        transaction.assert_called_once_with()
        list_all.assert_called_once_with(db_conn)


def test_list_applications_empty(db_conn):
    with (
        patch.object(applications, "transaction") as transaction,
        patch.object(
            applications.application_service,
            "list_all",
            return_value=[],
        ) as list_all,
    ):
        transaction.return_value.__enter__.return_value = db_conn

        result = applications.list()

        assert result == []
        list_all.assert_called_once_with(db_conn)


def test_list_applications_unexpected_error(db_conn):
    with (
        patch.object(applications, "transaction") as transaction,
        patch.object(
            applications.application_service,
            "list_all",
            side_effect=RuntimeError("Unexpected database error"),
        ),
    ):
        transaction.return_value.__enter__.return_value = db_conn

        with pytest.raises(ToolError) as exc_info:
            applications.list()

        assert str(exc_info.value) == "Unable to list applications."


def test_update_application(db_conn, application):
    application.role = "Senior Software Engineer"

    with (
        patch.object(applications, "transaction") as transaction,
        patch.object(
            applications.application_service,
            "update",
            return_value=application,
        ) as update,
    ):
        transaction.return_value.__enter__.return_value = db_conn

        result = applications.update(
            application_id=1,
            company="Acme",
            role="Senior Software Engineer",
            applied_at="12/20/2026",
            resume_type="Backend",
            source="LinkedIn",
            industry="Finance",
        )

        assert result == application

        transaction.assert_called_once_with()

        update.assert_called_once_with(
            db_conn,
            1,
            "Acme",
            "Senior Software Engineer",
            "12/20/2026",
            "Backend",
            "LinkedIn",
            "Finance",
        )


def test_update_application_default_source(db_conn, application):
    application.source = "other"

    with (
        patch.object(applications, "transaction") as transaction,
        patch.object(
            applications.application_service,
            "update",
            return_value=application,
        ) as update,
    ):
        transaction.return_value.__enter__.return_value = db_conn

        result = applications.update(
            application_id=1,
            company="Acme",
            role="Software Engineer",
            applied_at="12/20/2026",
            resume_type="Backend",
            industry="Finance",
        )

        assert result == application

        update.assert_called_once_with(
            db_conn,
            1,
            "Acme",
            "Software Engineer",
            "12/20/2026",
            "Backend",
            "other",
            "Finance",
        )


@pytest.mark.parametrize(
    "exception",
    [
        ResourceNotFoundError("Application not found"),
        ResourceNotFoundError("Resume type not found"),
        ValidationError("Invalid application date"),
    ],
)
def test_update_application_service_error(db_conn, exception):
    with (
        patch.object(applications, "transaction") as transaction,
        patch.object(
            applications.application_service,
            "update",
            side_effect=exception,
        ),
    ):
        transaction.return_value.__enter__.return_value = db_conn

        with pytest.raises(ToolError) as exc_info:
            applications.update(
                application_id=1,
                company="Acme",
                role="Software Engineer",
                applied_at="12/20/2026",
                resume_type="Backend",
            )

        assert str(exc_info.value) == str(exception)


def test_update_application_unexpected_error(db_conn):
    with (
        patch.object(applications, "transaction") as transaction,
        patch.object(
            applications.application_service,
            "update",
            side_effect=RuntimeError("Unexpected database error"),
        ),
    ):
        transaction.return_value.__enter__.return_value = db_conn

        with pytest.raises(ToolError) as exc_info:
            applications.update(
                application_id=1,
                company="Acme",
                role="Software Engineer",
                applied_at="12/20/2026",
                resume_type="Backend",
            )

        assert str(exc_info.value) == "Unable to update application."


def test_remove_application(db_conn):
    with (
        patch.object(applications, "transaction") as transaction,
        patch.object(
            applications.application_service,
            "remove",
            return_value=True,
        ) as remove,
    ):
        transaction.return_value.__enter__.return_value = db_conn

        applications.remove(1)

        transaction.assert_called_once_with()
        remove.assert_called_once_with(db_conn, 1)


def test_remove_application_not_found(db_conn):
    with (
        patch.object(applications, "transaction") as transaction,
        patch.object(
            applications.application_service,
            "remove",
            side_effect=ResourceNotFoundError("Application not found"),
        ),
    ):
        transaction.return_value.__enter__.return_value = db_conn

        with pytest.raises(ToolError) as exc_info:
            applications.remove(1)

        assert str(exc_info.value) == "Application not found"


def test_remove_application_unexpected_error(db_conn):
    with (
        patch.object(applications, "transaction") as transaction,
        patch.object(
            applications.application_service,
            "remove",
            side_effect=RuntimeError("Unexpected database error"),
        ),
    ):
        transaction.return_value.__enter__.return_value = db_conn

        with pytest.raises(ToolError) as exc_info:
            applications.remove(1)

        assert str(exc_info.value) == "Unable to remove application."


def test_add_application_with_null_applied_at(db_conn):
    application = Application(
        id=1,
        company="Acme",
        role="Software Engineer",
        applied_at=None,
        resume_type_id=1,
        source="LinkedIn",
        created_at="2026-12-20",
        updated_at="2026-12-20",
        industry_id=1,
    )

    with (
        patch.object(applications, "transaction") as transaction,
        patch.object(
            applications.application_service,
            "create",
            return_value=application,
        ) as create,
    ):
        transaction.return_value.__enter__.return_value = db_conn

        result = applications.add(
            company="Acme",
            role="Software Engineer",
            resume_type="Backend",
            source="LinkedIn",
            industry="Finance",
        )

        assert result == application
        assert result.applied_at is None

        transaction.assert_called_once_with()

        create.assert_called_once_with(
            db_conn,
            "Acme",
            "Software Engineer",
            None,
            "Backend",
            "LinkedIn",
            "Finance",
        )


def test_update_application_with_null_applied_at(db_conn):
    application = Application(
        id=1,
        company="Acme",
        role="Software Engineer",
        applied_at=None,
        resume_type_id=1,
        source="LinkedIn",
        created_at="2026-12-20",
        updated_at="2026-12-20",
        industry_id=1,
    )

    with (
        patch.object(applications, "transaction") as transaction,
        patch.object(
            applications.application_service,
            "update",
            return_value=application,
        ) as update,
    ):
        transaction.return_value.__enter__.return_value = db_conn

        result = applications.update(
            application_id=1,
            company="Acme",
            role="Software Engineer",
            resume_type="Backend",
            source="LinkedIn",
            industry="Finance",
        )

        assert result == application
        assert result.applied_at is None

        transaction.assert_called_once_with()

        update.assert_called_once_with(
            db_conn,
            1,
            "Acme",
            "Software Engineer",
            None,
            "Backend",
            "LinkedIn",
            "Finance",
        )


def test_add_application_with_unknown_industry(db_conn):
    exception = ResourceNotFoundError("Industry 'Nonexistent' not found.")

    with (
        patch.object(applications, "transaction") as transaction,
        patch.object(
            applications.application_service,
            "create",
            side_effect=exception,
        ) as create,
    ):
        transaction.return_value.__enter__.return_value = db_conn

        with pytest.raises(ToolError) as exc_info:
            applications.add(
                company="Acme",
                role="Software Engineer",
                resume_type="Backend",
                applied_at="12/20/2026",
                source="LinkedIn",
                industry="Nonexistent",
            )

        assert str(exc_info.value) == str(exception)

        transaction.assert_called_once_with()
        create.assert_called_once_with(
            db_conn,
            "Acme",
            "Software Engineer",
            "12/20/2026",
            "Backend",
            "LinkedIn",
            "Nonexistent",
        )


def test_update_application_with_unknown_industry(db_conn):
    exception = ResourceNotFoundError("Industry 'Nonexistent' not found.")

    with (
        patch.object(applications, "transaction") as transaction,
        patch.object(
            applications.application_service,
            "update",
            side_effect=exception,
        ) as update,
    ):
        transaction.return_value.__enter__.return_value = db_conn

        with pytest.raises(ToolError) as exc_info:
            applications.update(
                application_id=1,
                company="Acme",
                role="Software Engineer",
                resume_type="Backend",
                applied_at="12/20/2026",
                source="LinkedIn",
                industry="Nonexistent",
            )

        assert str(exc_info.value) == str(exception)

        transaction.assert_called_once_with()
        update.assert_called_once_with(
            db_conn,
            1,
            "Acme",
            "Software Engineer",
            "12/20/2026",
            "Backend",
            "LinkedIn",
            "Nonexistent",
        )

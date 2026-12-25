from unittest.mock import Mock, patch

import pytest
from rich.console import Console

from rejected.cli import applications
from rejected.exceptions import (
    ResourceNotFoundError,
    ValidationError,
)
from rejected.models.application import Application


def test_add_application(cli_runner, db_conn):
    application = Mock(id=1)

    with (
        patch.object(applications, "transaction") as tx,
        patch.object(
            applications.application_service,
            "create",
            return_value=application,
        ) as create,
    ):
        tx.return_value.__enter__.return_value = db_conn

        result = cli_runner.invoke(
            applications.app,
            [
                "add",
                "Acme",
                "Software Engineer",
                "Backend",
                "--source",
                "LinkedIn",
                "--applied-at",
                "12/16/2026",
                "--industry",
                "Finance",
            ],
        )

    assert result.exit_code == 0
    assert "Successfully created application" in result.output

    create.assert_called_once_with(
        db_conn,
        "Acme",
        "Software Engineer",
        "12/16/2026",
        "Backend",
        "LinkedIn",
        "Finance",
    )


def test_add_application_without_source(cli_runner, db_conn):
    application = Mock(id=1)

    with (
        patch.object(applications, "transaction") as tx,
        patch.object(
            applications.application_service,
            "create",
            return_value=application,
        ) as create,
    ):
        tx.return_value.__enter__.return_value = db_conn

        result = cli_runner.invoke(
            applications.app,
            [
                "add",
                "Acme",
                "Software Engineer",
                "Backend",
                "--applied-at",
                "12/16/2026",
                "--industry",
                "Finance",
            ],
        )

    assert result.exit_code == 0

    create.assert_called_once_with(
        db_conn,
        "Acme",
        "Software Engineer",
        "12/16/2026",
        "Backend",
        "other",
        "Finance",
    )


@pytest.mark.parametrize(
    "exception",
    [
        ResourceNotFoundError("Resume type not found"),
        ValidationError("Invalid date format"),
    ],
)
def test_add_handles_service_errors(cli_runner, db_conn, exception):
    with (
        patch.object(applications, "transaction") as tx,
        patch.object(
            applications.application_service,
            "create",
            side_effect=exception,
        ),
    ):
        tx.return_value.__enter__.return_value = db_conn

        result = cli_runner.invoke(
            applications.app,
            [
                "add",
                "Acme",
                "Software Engineer",
                "Backend",
                "--applied-at",
                "12/16/2026",
            ],
        )

    assert result.exit_code == 1
    assert str(exception) in result.output


def test_list_applications(cli_runner, db_conn):
    records = [
        Mock(
            id=1,
            company="Acme",
            role="Software Engineer",
            applied_at="2026-12-20",
            resume_type_id=1,
            source="LinkedIn",
            industry_id=2,
        ),
        Mock(
            id=2,
            company="Example Corp",
            role="Data Engineer",
            applied_at="2026-12-20",
            resume_type_id=3,
            source="Indeed",
            industry_id=4,
        ),
    ]

    with (
        patch.object(applications, "transaction") as tx,
        patch.object(
            applications.application_service,
            "list_all",
            return_value=records,
        ) as list_all,
        patch.object(
            applications,
            "console",
            Console(width=160),
        ),
    ):
        tx.return_value.__enter__.return_value = db_conn

        result = cli_runner.invoke(
            applications.app,
            ["list"],
            terminal_width=160,
        )
        print(result.output)

    assert result.exit_code == 0
    assert "Acme" in result.output
    assert "Software Engineer" in result.output
    assert "Example Corp" in result.output
    assert "Data Engineer" in result.output
    assert "1" in result.output
    assert "2" in result.output

    list_all.assert_called_once_with(db_conn)


def test_list_applications_empty(cli_runner, db_conn):
    with (
        patch.object(applications, "transaction") as tx,
        patch.object(
            applications.application_service,
            "list_all",
            return_value=[],
        ) as list_all,
    ):
        tx.return_value.__enter__.return_value = db_conn

        result = cli_runner.invoke(
            applications.app,
            ["list"],
        )

    assert result.exit_code == 0

    list_all.assert_called_once_with(db_conn)


def test_update_application(cli_runner, db_conn):
    application = Mock(id=1)

    with (
        patch.object(applications, "transaction") as tx,
        patch.object(
            applications.application_service,
            "update",
            return_value=application,
        ) as update,
    ):
        tx.return_value.__enter__.return_value = db_conn

        result = cli_runner.invoke(
            applications.app,
            [
                "update",
                "1",
                "Acme",
                "Senior Software Engineer",
                "Backend",
                "--applied-at",
                "12/16/2026",
                "--source",
                "LinkedIn",
                "--industry",
                "Finance",
            ],
        )

    assert result.exit_code == 0
    assert "Successfully updated application" in result.output

    update.assert_called_once_with(
        db_conn,
        1,
        "Acme",
        "Senior Software Engineer",
        "12/16/2026",
        "Backend",
        "LinkedIn",
        "Finance",
    )


@pytest.mark.parametrize(
    "exception",
    [
        ResourceNotFoundError("Application not found"),
        ValidationError("Invalid date format"),
    ],
)
def test_update_handles_service_errors(cli_runner, db_conn, exception):
    with (
        patch.object(applications, "transaction") as tx,
        patch.object(
            applications.application_service,
            "update",
            side_effect=exception,
        ),
    ):
        tx.return_value.__enter__.return_value = db_conn

        result = cli_runner.invoke(
            applications.app,
            [
                "update",
                "1",
                "Acme",
                "Software Engineer",
                "Backend",
            ],
        )

    assert result.exit_code == 1
    assert str(exception) in result.output


def test_remove_application(cli_runner, db_conn):
    with (
        patch.object(applications, "transaction") as tx,
        patch.object(
            applications.application_service,
            "remove",
            return_value=True,
        ) as remove,
    ):
        tx.return_value.__enter__.return_value = db_conn

        result = cli_runner.invoke(
            applications.app,
            ["remove", "1"],
        )

    assert result.exit_code == 0
    assert "Successfully removed application" in result.output

    remove.assert_called_once_with(db_conn, 1)


def test_remove_application_not_found(cli_runner, db_conn):
    exception = ResourceNotFoundError("Application not found")

    with (
        patch.object(applications, "transaction") as tx,
        patch.object(
            applications.application_service,
            "remove",
            side_effect=exception,
        ),
    ):
        tx.return_value.__enter__.return_value = db_conn

        result = cli_runner.invoke(
            applications.app,
            ["remove", "999"],
        )

    assert result.exit_code == 1
    assert str(exception) in result.output


@pytest.mark.parametrize(
    "args",
    [
        [
            "update",
            "abc",
            "Acme",
            "Software Engineer",
            "12/16/2026",
            "Backend",
        ],
        ["remove", "abc"],
    ],
)
def test_invalid_application_id(cli_runner, args):
    with patch.object(applications, "transaction") as tx:
        result = cli_runner.invoke(applications.app, args)

    assert result.exit_code == 2
    tx.assert_not_called()


def test_list_applications_with_null_applied_at(cli_runner, db_conn):
    application = Application(
        id=1,
        company="Acme",
        role="Software Engineer",
        applied_at=None,
        resume_type_id=1,
        source="LinkedIn",
        industry_id=1,
        created_at="2026-12-20",
        updated_at="2026-12-20",
    )

    with (
        patch.object(applications, "transaction") as transaction,
        patch.object(
            applications.application_service,
            "list_all",
            return_value=[application],
        ) as list_all,
    ):
        transaction.return_value.__enter__.return_value = db_conn

        result = cli_runner.invoke(
            applications.app,
            ["list"],
            terminal_width=160,
        )

        assert result.exit_code == 0
        assert "Acme" in result.output
        assert "Software Engineer" in result.output
        assert "—" in result.output

        transaction.assert_called_once_with()
        list_all.assert_called_once_with(db_conn)


def test_add_application_with_null_applied_at(cli_runner, db_conn):
    application = Application(
        id=1,
        company="Acme",
        role="Software Engineer",
        applied_at=None,
        resume_type_id=1,
        source="LinkedIn",
        industry_id=1,
        created_at="2026-12-20",
        updated_at="2026-12-20",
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

        result = cli_runner.invoke(
            applications.app,
            [
                "add",
                "Acme",
                "Software Engineer",
                "Backend",
                "--source",
                "LinkedIn",
                "--industry",
                "Finance",
            ],
        )

        assert result.exit_code == 0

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


def test_add_application_with_unknown_industry(cli_runner, db_conn):
    exception = ResourceNotFoundError("Industry 'Nonexistent' not found.")

    with (
        patch.object(applications, "transaction") as tx,
        patch.object(
            applications.application_service,
            "create",
            side_effect=exception,
        ) as create,
    ):
        tx.return_value.__enter__.return_value = db_conn

        result = cli_runner.invoke(
            applications.app,
            [
                "add",
                "Acme",
                "Software Engineer",
                "Backend",
                "--applied-at",
                "12/20/2026",
                "--source",
                "LinkedIn",
                "--industry",
                "Nonexistent",
            ],
        )

    assert result.exit_code == 1
    assert str(exception) in result.output

    create.assert_called_once_with(
        db_conn,
        "Acme",
        "Software Engineer",
        "12/20/2026",
        "Backend",
        "LinkedIn",
        "Nonexistent",
    )


def test_update_application_with_unknown_industry(cli_runner, db_conn):
    exception = ResourceNotFoundError("Industry 'Nonexistent' not found.")

    with (
        patch.object(applications, "transaction") as tx,
        patch.object(
            applications.application_service,
            "update",
            side_effect=exception,
        ) as update,
    ):
        tx.return_value.__enter__.return_value = db_conn

        result = cli_runner.invoke(
            applications.app,
            [
                "update",
                "1",
                "Acme",
                "Software Engineer",
                "Backend",
                "--applied-at",
                "12/20/2026",
                "--source",
                "LinkedIn",
                "--industry",
                "Nonexistent",
            ],
        )

    assert result.exit_code == 1
    assert str(exception) in result.output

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

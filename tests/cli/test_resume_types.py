from datetime import datetime
from unittest.mock import Mock, patch

import pytest
from exceptions import (
    ResourceNotFoundError,
    ValidationError,
)

from rejected.cli import resume_types
from rejected.models.resume_type import ResumeType


def test_add_resume_type(cli_runner, db_conn):
    resume_type = Mock(id=1, name="Backend")

    with (
        patch.object(resume_types, "transaction") as tx,
        patch.object(
            resume_types.resume_type_service,
            "create",
            return_value=resume_type,
        ) as create,
    ):
        tx.return_value.__enter__.return_value = db_conn

        result = cli_runner.invoke(
            resume_types.app,
            ["add", "Backend"],
        )

    assert result.exit_code == 0
    assert "Successfully created resume type" in result.output

    create.assert_called_once_with(db_conn, "Backend")


def test_add_handles_validation_error(cli_runner, db_conn):
    exception = ValidationError("Resume type already exists")

    with (
        patch.object(resume_types, "transaction") as tx,
        patch.object(
            resume_types.resume_type_service,
            "create",
            side_effect=exception,
        ),
    ):
        tx.return_value.__enter__.return_value = db_conn

        result = cli_runner.invoke(
            resume_types.app,
            ["add", "Backend"],
        )

    assert result.exit_code == 1
    assert str(exception) in result.output


def test_list_resume_types(cli_runner, db_conn):
    records = [
        ResumeType(
            id=1,
            name="Backend",
            created_at=datetime.strptime("2026-12-01", "%Y-%m-%d"),
            updated_at=datetime.strptime("2026-12-01", "%Y-%m-%d"),
        ),
        ResumeType(
            id=2,
            name="Data Engineering",
            created_at=datetime.strptime("2026-12-02", "%Y-%m-%d"),
            updated_at=datetime.strptime("2026-12-02", "%Y-%m-%d"),
        ),
    ]

    with (
        patch.object(resume_types, "transaction") as tx,
        patch.object(
            resume_types.resume_type_service,
            "list_all",
            return_value=records,
        ) as list_all,
    ):
        tx.return_value.__enter__.return_value = db_conn

        result = cli_runner.invoke(
            resume_types.app,
            ["list"],
            terminal_width=160,
        )

    assert result.exit_code == 0
    assert "Backend" in result.output
    assert "Data Engineering" in result.output

    list_all.assert_called_once_with(db_conn)


def test_list_resume_types_empty(cli_runner, db_conn):
    with (
        patch.object(resume_types, "transaction") as tx,
        patch.object(
            resume_types.resume_type_service,
            "list_all",
            return_value=[],
        ) as list_all,
    ):
        tx.return_value.__enter__.return_value = db_conn

        result = cli_runner.invoke(
            resume_types.app,
            ["list"],
        )

    assert result.exit_code == 0

    list_all.assert_called_once_with(db_conn)


def test_update_resume_type(cli_runner, db_conn):
    resume_type = Mock(id=1, name="Data Engineering")

    with (
        patch.object(resume_types, "transaction") as tx,
        patch.object(
            resume_types.resume_type_service,
            "update",
            return_value=resume_type,
        ) as update,
    ):
        tx.return_value.__enter__.return_value = db_conn

        result = cli_runner.invoke(
            resume_types.app,
            ["update", "1", "Data Engineering"],
        )

    assert result.exit_code == 0
    assert "Successfully updated resume type" in result.output

    update.assert_called_once_with(
        db_conn,
        1,
        "Data Engineering",
    )


@pytest.mark.parametrize(
    "exception",
    [
        ResourceNotFoundError("Resume type not found"),
        ValidationError("Resume type already exists"),
    ],
)
def test_update_handles_service_errors(cli_runner, db_conn, exception):
    with (
        patch.object(resume_types, "transaction") as tx,
        patch.object(
            resume_types.resume_type_service,
            "update",
            side_effect=exception,
        ),
    ):
        tx.return_value.__enter__.return_value = db_conn

        result = cli_runner.invoke(
            resume_types.app,
            ["update", "1", "Data Engineering"],
        )

    assert result.exit_code == 1
    assert str(exception) in result.output


def test_remove_resume_type(cli_runner, db_conn):
    with (
        patch.object(resume_types, "transaction") as tx,
        patch.object(
            resume_types.resume_type_service,
            "remove",
            return_value=True,
        ) as remove,
    ):
        tx.return_value.__enter__.return_value = db_conn

        result = cli_runner.invoke(
            resume_types.app,
            ["remove", "1"],
        )

    assert result.exit_code == 0
    assert "Successfully removed resume type" in result.output

    remove.assert_called_once_with(db_conn, 1)


def test_remove_resume_type_not_found(cli_runner, db_conn):
    exception = ResourceNotFoundError("Resume type not found")

    with (
        patch.object(resume_types, "transaction") as tx,
        patch.object(
            resume_types.resume_type_service,
            "remove",
            side_effect=exception,
        ),
    ):
        tx.return_value.__enter__.return_value = db_conn

        result = cli_runner.invoke(
            resume_types.app,
            ["remove", "999"],
        )

    assert result.exit_code == 1
    assert str(exception) in result.output


@pytest.mark.parametrize(
    "args",
    [
        ["update", "abc", "Backend"],
        ["remove", "abc"],
    ],
)
def test_invalid_resume_type_id(cli_runner, args):
    with patch.object(resume_types, "transaction") as tx:
        result = cli_runner.invoke(
            resume_types.app,
            args,
        )

    assert result.exit_code == 2
    tx.assert_not_called()

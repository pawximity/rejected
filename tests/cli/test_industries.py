from unittest.mock import Mock, patch

import pytest

from rejected.cli import industries
from rejected.exceptions import (
    ResourceNotFoundError,
    ValidationError,
)
from rejected.models.industry import Industry


def test_add_industry(cli_runner, db_conn):
    industry = Mock(id=1, name="Healthcare")

    with (
        patch.object(industries, "transaction") as tx,
        patch.object(
            industries.industry_service,
            "create",
            return_value=industry,
        ) as create,
    ):
        tx.return_value.__enter__.return_value = db_conn

        result = cli_runner.invoke(
            industries.app,
            ["add", "Healthcare"],
        )

    assert result.exit_code == 0
    assert "Successfully created industry" in result.output

    create.assert_called_once_with(db_conn, "Healthcare")


def test_add_handles_validation_error(cli_runner, db_conn):
    exception = ValidationError("Industry already exists")

    with (
        patch.object(industries, "transaction") as tx,
        patch.object(
            industries.industry_service,
            "create",
            side_effect=exception,
        ),
    ):
        tx.return_value.__enter__.return_value = db_conn

        result = cli_runner.invoke(
            industries.app,
            ["add", "Healthcare"],
        )

    assert result.exit_code == 1
    assert str(exception) in result.output


def test_list_industries(cli_runner, db_conn):
    records = [
        Industry(
            id=1,
            name="Healthcare",
            created_at="2026-12-01",
            updated_at="2026-12-01",
        ),
        Industry(
            id=2,
            name="Financial Services",
            created_at="2026-12-01",
            updated_at="2026-12-01",
        ),
    ]

    with (
        patch.object(industries, "transaction") as tx,
        patch.object(
            industries.industry_service,
            "list_all",
            return_value=records,
        ) as list_all,
    ):
        tx.return_value.__enter__.return_value = db_conn

        result = cli_runner.invoke(
            industries.app,
            ["list"],
            terminal_width=160,
        )

    assert result.exit_code == 0
    assert "Healthcare" in result.output
    assert "Financial Services" in result.output

    list_all.assert_called_once_with(db_conn)


def test_list_industries_empty(cli_runner, db_conn):
    with (
        patch.object(industries, "transaction") as tx,
        patch.object(
            industries.industry_service,
            "list_all",
            return_value=[],
        ) as list_all,
    ):
        tx.return_value.__enter__.return_value = db_conn

        result = cli_runner.invoke(
            industries.app,
            ["list"],
        )

    assert result.exit_code == 0

    list_all.assert_called_once_with(db_conn)


def test_update_industry(cli_runner, db_conn):
    industry = Mock(id=1, name="Financial Services")

    with (
        patch.object(industries, "transaction") as tx,
        patch.object(
            industries.industry_service,
            "update",
            return_value=industry,
        ) as update,
    ):
        tx.return_value.__enter__.return_value = db_conn

        result = cli_runner.invoke(
            industries.app,
            ["update", "1", "Financial Services"],
        )

    assert result.exit_code == 0
    assert "Successfully updated industry" in result.output

    update.assert_called_once_with(
        db_conn,
        1,
        "Financial Services",
    )


@pytest.mark.parametrize(
    "exception",
    [
        ResourceNotFoundError("Industry not found"),
        ValidationError("Industry already exists"),
    ],
)
def test_update_handles_service_errors(cli_runner, db_conn, exception):
    with (
        patch.object(industries, "transaction") as tx,
        patch.object(
            industries.industry_service,
            "update",
            side_effect=exception,
        ),
    ):
        tx.return_value.__enter__.return_value = db_conn

        result = cli_runner.invoke(
            industries.app,
            ["update", "1", "Financial Services"],
        )

    assert result.exit_code == 1
    assert str(exception) in result.output


def test_remove_industry(cli_runner, db_conn):
    with (
        patch.object(industries, "transaction") as tx,
        patch.object(
            industries.industry_service,
            "remove",
            return_value=True,
        ) as remove,
    ):
        tx.return_value.__enter__.return_value = db_conn

        result = cli_runner.invoke(
            industries.app,
            ["remove", "1"],
        )

    assert result.exit_code == 0
    assert "Successfully removed industry" in result.output

    remove.assert_called_once_with(db_conn, 1)


def test_remove_industry_not_found(cli_runner, db_conn):
    exception = ResourceNotFoundError("Industry not found")

    with (
        patch.object(industries, "transaction") as tx,
        patch.object(
            industries.industry_service,
            "remove",
            side_effect=exception,
        ),
    ):
        tx.return_value.__enter__.return_value = db_conn

        result = cli_runner.invoke(
            industries.app,
            ["remove", "999"],
        )

    assert result.exit_code == 1
    assert str(exception) in result.output


@pytest.mark.parametrize(
    "args",
    [
        ["update", "abc", "Healthcare"],
        ["remove", "abc"],
    ],
)
def test_invalid_industry_id(cli_runner, args):
    with patch.object(industries, "transaction") as tx:
        result = cli_runner.invoke(
            industries.app,
            args,
        )

    assert result.exit_code == 2
    tx.assert_not_called()

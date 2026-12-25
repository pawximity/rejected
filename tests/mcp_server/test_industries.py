from unittest.mock import patch

import pytest
from mcp.server.mcpserver.exceptions import ToolError

from rejected.exceptions import ResourceNotFoundError, ValidationError
from rejected.mcp_server import industries
from rejected.models.industry import Industry


@pytest.fixture
def industry():
    return Industry(
        id=1,
        name="Healthcare",
        created_at="2026-12-20",
        updated_at="2026-12-20",
    )


def test_add_industry(db_conn, industry):
    with (
        patch.object(industries, "transaction") as transaction,
        patch.object(
            industries.industry_service,
            "create",
            return_value=industry,
        ) as create,
    ):
        transaction.return_value.__enter__.return_value = db_conn

        result = industries.add("Healthcare")

        assert result == industry

        transaction.assert_called_once_with()
        create.assert_called_once_with(db_conn, "Healthcare")


@pytest.mark.parametrize(
    "exception",
    [
        ValidationError("Industry already exists"),
        ValidationError("Industry name cannot be empty"),
    ],
)
def test_add_industry_service_error(db_conn, exception):
    with (
        patch.object(industries, "transaction") as transaction,
        patch.object(
            industries.industry_service,
            "create",
            side_effect=exception,
        ),
    ):
        transaction.return_value.__enter__.return_value = db_conn

        with pytest.raises(ToolError) as exc_info:
            industries.add("Healthcare")

        assert str(exc_info.value) == str(exception)


def test_add_industry_unexpected_error(db_conn):
    with (
        patch.object(industries, "transaction") as transaction,
        patch.object(
            industries.industry_service,
            "create",
            side_effect=RuntimeError("Unexpected database error"),
        ),
    ):
        transaction.return_value.__enter__.return_value = db_conn

        with pytest.raises(ToolError) as exc_info:
            industries.add("Healthcare")

        assert str(exc_info.value) == "Unable to create industry."


def test_list_industries(db_conn, industry):
    with (
        patch.object(industries, "transaction") as transaction,
        patch.object(
            industries.industry_service,
            "list_all",
            return_value=[industry],
        ) as list_all,
    ):
        transaction.return_value.__enter__.return_value = db_conn

        result = industries.list()

        assert result == [industry]

        transaction.assert_called_once_with()
        list_all.assert_called_once_with(db_conn)


def test_list_industries_empty(db_conn):
    with (
        patch.object(industries, "transaction") as transaction,
        patch.object(
            industries.industry_service,
            "list_all",
            return_value=[],
        ) as list_all,
    ):
        transaction.return_value.__enter__.return_value = db_conn

        result = industries.list()

        assert result == []

        list_all.assert_called_once_with(db_conn)


def test_list_industries_unexpected_error(db_conn):
    with (
        patch.object(industries, "transaction") as transaction,
        patch.object(
            industries.industry_service,
            "list_all",
            side_effect=RuntimeError("Unexpected database error"),
        ),
    ):
        transaction.return_value.__enter__.return_value = db_conn

        with pytest.raises(ToolError) as exc_info:
            industries.list()

        assert str(exc_info.value) == "Unable to list industries."


def test_update_industry(db_conn, industry):
    industry.name = "Financial Services"

    with (
        patch.object(industries, "transaction") as transaction,
        patch.object(
            industries.industry_service,
            "update",
            return_value=industry,
        ) as update,
    ):
        transaction.return_value.__enter__.return_value = db_conn

        result = industries.update(1, "Financial Services")

        assert result == industry

        transaction.assert_called_once_with()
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
        ValidationError("Industry name cannot be empty"),
    ],
)
def test_update_industry_service_error(db_conn, exception):
    with (
        patch.object(industries, "transaction") as transaction,
        patch.object(
            industries.industry_service,
            "update",
            side_effect=exception,
        ),
    ):
        transaction.return_value.__enter__.return_value = db_conn

        with pytest.raises(ToolError) as exc_info:
            industries.update(1, "Financial Services")

        assert str(exc_info.value) == str(exception)


def test_update_industry_unexpected_error(db_conn):
    with (
        patch.object(industries, "transaction") as transaction,
        patch.object(
            industries.industry_service,
            "update",
            side_effect=RuntimeError("Unexpected database error"),
        ),
    ):
        transaction.return_value.__enter__.return_value = db_conn

        with pytest.raises(ToolError) as exc_info:
            industries.update(1, "Financial Services")

        assert str(exc_info.value) == "Unable to update industry."


def test_remove_industry(db_conn):
    with (
        patch.object(industries, "transaction") as transaction,
        patch.object(
            industries.industry_service,
            "remove",
            return_value=True,
        ) as remove,
    ):
        transaction.return_value.__enter__.return_value = db_conn

        industries.remove(1)

        transaction.assert_called_once_with()
        remove.assert_called_once_with(db_conn, 1)


@pytest.mark.parametrize(
    "exception",
    [
        ResourceNotFoundError("Industry not found"),
        ValidationError("Industry is referenced by applications"),
    ],
)
def test_remove_industry_service_error(db_conn, exception):
    with (
        patch.object(industries, "transaction") as transaction,
        patch.object(
            industries.industry_service,
            "remove",
            side_effect=exception,
        ),
    ):
        transaction.return_value.__enter__.return_value = db_conn

        with pytest.raises(ToolError) as exc_info:
            industries.remove(1)

        assert str(exc_info.value) == str(exception)


def test_remove_industry_unexpected_error(db_conn):
    with (
        patch.object(industries, "transaction") as transaction,
        patch.object(
            industries.industry_service,
            "remove",
            side_effect=RuntimeError("Unexpected database error"),
        ),
    ):
        transaction.return_value.__enter__.return_value = db_conn

        with pytest.raises(ToolError) as exc_info:
            industries.remove(1)

        assert str(exc_info.value) == "Unable to remove industry."

import sqlite3
from unittest.mock import Mock, patch

import pytest

from rejected.exceptions import ResourceNotFoundError, ValidationError
from rejected.models.industry import Industry
from rejected.service import industry_service


@pytest.fixture
def conn():
    return Mock(spec=sqlite3.Connection)


@pytest.fixture
def industry():
    return Mock(
        spec=Industry,
        id=1,
        name="Finance",
    )


def test_list_all_returns_industries(conn, industry):
    industries = [industry]

    with patch.object(
        industry_service.industry_repository,
        "find_all",
        return_value=industries,
    ) as mock_find_all:
        result = industry_service.list_all(conn)

    assert result == industries
    mock_find_all.assert_called_once_with(conn)


def test_list_all_returns_empty_list(conn):
    with patch.object(
        industry_service.industry_repository,
        "find_all",
        return_value=[],
    ) as mock_find_all:
        result = industry_service.list_all(conn)

    assert result == []
    mock_find_all.assert_called_once_with(conn)


def test_create_returns_industry(conn, industry):
    with (
        patch.object(
            industry_service.industry_repository,
            "find_by_name",
            return_value=None,
        ) as mock_find_by_name,
        patch.object(
            industry_service.industry_repository,
            "insert",
            return_value=industry,
        ) as mock_insert,
    ):
        result = industry_service.create(conn, "  Finance  ")

    assert result is industry

    mock_find_by_name.assert_called_once_with(conn, "Finance")
    mock_insert.assert_called_once_with(conn, "Finance")


def test_create_raises_validation_error_for_duplicate_name(conn, industry):
    with (
        patch.object(
            industry_service.industry_repository,
            "find_by_name",
            return_value=industry,
        ) as mock_find_by_name,
        patch.object(
            industry_service.industry_repository,
            "insert",
        ) as mock_insert,
    ):
        with pytest.raises(ValidationError, match="already exists"):
            industry_service.create(conn, "Finance")

    mock_find_by_name.assert_called_once_with(conn, "Finance")
    mock_insert.assert_not_called()


@pytest.mark.parametrize("name", ["", " ", "   "])
def test_create_raises_validation_error_for_empty_name(conn, name):
    with (
        patch.object(
            industry_service.industry_repository,
            "find_by_name",
        ) as mock_find_by_name,
        patch.object(
            industry_service.industry_repository,
            "insert",
        ) as mock_insert,
    ):
        with pytest.raises(
            ValidationError,
            match="Industry name cannot be empty",
        ):
            industry_service.create(conn, name)

    mock_find_by_name.assert_not_called()
    mock_insert.assert_not_called()


def test_create_raises_runtime_error_when_insert_returns_none(conn):
    with (
        patch.object(
            industry_service.industry_repository,
            "find_by_name",
            return_value=None,
        ),
        patch.object(
            industry_service.industry_repository,
            "insert",
            return_value=None,
        ) as mock_insert,
    ):
        with pytest.raises(
            RuntimeError,
            match="Failed to create industry",
        ):
            industry_service.create(conn, "Finance")

    mock_insert.assert_called_once_with(conn, "Finance")


def test_update_returns_updated_industry(conn):
    updated_industry = Mock(
        spec=Industry,
        id=1,
        name="Healthcare",
    )

    with (
        patch.object(
            industry_service.industry_repository,
            "find_by_name",
            return_value=None,
        ) as mock_find_by_name,
        patch.object(
            industry_service.industry_repository,
            "update",
            return_value=updated_industry,
        ) as mock_update,
    ):
        result = industry_service.update(conn, 1, "  Healthcare  ")

    assert result is updated_industry

    mock_find_by_name.assert_called_once_with(conn, "Healthcare")
    mock_update.assert_called_once_with(conn, 1, "Healthcare")


def test_update_allows_existing_name_for_same_industry(conn, industry):
    with (
        patch.object(
            industry_service.industry_repository,
            "find_by_name",
            return_value=industry,
        ) as mock_find_by_name,
        patch.object(
            industry_service.industry_repository,
            "update",
            return_value=industry,
        ) as mock_update,
    ):
        result = industry_service.update(conn, 1, "Finance")

    assert result is industry

    mock_find_by_name.assert_called_once_with(conn, "Finance")
    mock_update.assert_called_once_with(conn, 1, "Finance")


def test_update_raises_validation_error_for_duplicate_name(conn):
    existing_industry = Mock(
        spec=Industry,
        id=2,
        name="Healthcare",
    )

    with (
        patch.object(
            industry_service.industry_repository,
            "find_by_name",
            return_value=existing_industry,
        ) as mock_find_by_name,
        patch.object(
            industry_service.industry_repository,
            "update",
        ) as mock_update,
    ):
        with pytest.raises(ValidationError, match="already exists"):
            industry_service.update(conn, 1, "Healthcare")

    mock_find_by_name.assert_called_once_with(conn, "Healthcare")
    mock_update.assert_not_called()


@pytest.mark.parametrize("name", ["", " ", "   "])
def test_update_raises_validation_error_for_empty_name(conn, name):
    with (
        patch.object(
            industry_service.industry_repository,
            "find_by_name",
        ) as mock_find_by_name,
        patch.object(
            industry_service.industry_repository,
            "update",
        ) as mock_update,
    ):
        with pytest.raises(
            ValidationError,
            match="Industry name cannot be empty",
        ):
            industry_service.update(conn, 1, name)

    mock_find_by_name.assert_not_called()
    mock_update.assert_not_called()


def test_update_raises_resource_not_found_for_missing_industry(conn):
    with (
        patch.object(
            industry_service.industry_repository,
            "find_by_name",
            return_value=None,
        ),
        patch.object(
            industry_service.industry_repository,
            "update",
            return_value=None,
        ) as mock_update,
    ):
        with pytest.raises(
            ResourceNotFoundError,
            match="No industry found",
        ):
            industry_service.update(conn, 999, "Finance")

    mock_update.assert_called_once_with(conn, 999, "Finance")


def test_remove_returns_true(conn):
    with patch.object(
        industry_service.industry_repository,
        "delete",
        return_value=True,
    ) as mock_delete:
        result = industry_service.remove(conn, 1)

    assert result is True
    mock_delete.assert_called_once_with(conn, 1)


def test_remove_raises_resource_not_found_for_missing_industry(conn):
    with patch.object(
        industry_service.industry_repository,
        "delete",
        return_value=False,
    ) as mock_delete:
        with pytest.raises(
            ResourceNotFoundError,
            match="No industry found",
        ):
            industry_service.remove(conn, 999)

    mock_delete.assert_called_once_with(conn, 999)


@pytest.mark.parametrize(
    "name, expected_name",
    [
        ("Finance", "Finance"),
        ("finance", "finance"),
        ("FINANCE", "FINANCE"),
        ("  Finance  ", "Finance"),
        ("\tFinance\n", "Finance"),
        ("Cloud Infrastructure", "Cloud Infrastructure"),
        ("  Cloud Infrastructure  ", "Cloud Infrastructure"),
        ("Cloud  Infrastructure", "Cloud  Infrastructure"),
    ],
)
def test_normalize_name_returns_normalized_name(name, expected_name):
    assert industry_service.normalize_name(name) == expected_name


@pytest.mark.parametrize(
    "name",
    [
        "",
        " ",
        "   ",
        "\t",
        "\n",
        " \t\n ",
    ],
)
def test_normalize_name_raises_validation_error(name):
    with pytest.raises(
        ValidationError,
        match="Industry name cannot be empty",
    ):
        industry_service.normalize_name(name)


def test_remove_raises_validation_error_for_referenced_industry(conn):
    exception = sqlite3.IntegrityError("FOREIGN KEY constraint failed")
    exception.sqlite_errorcode = sqlite3.SQLITE_CONSTRAINT_FOREIGNKEY

    with patch.object(
        industry_service.industry_repository,
        "delete",
        side_effect=exception,
    ) as mock_delete:
        with pytest.raises(
            ValidationError,
            match="referenced by one or more applications",
        ):
            industry_service.remove(conn, 1)

    mock_delete.assert_called_once_with(conn, 1)


def test_remove_reraises_non_foreign_key_integrity_error(conn):
    exception = sqlite3.IntegrityError("NOT NULL constraint failed")
    exception.sqlite_errorcode = sqlite3.SQLITE_CONSTRAINT_NOTNULL

    with patch.object(
        industry_service.industry_repository,
        "delete",
        side_effect=exception,
    ) as mock_delete:
        with pytest.raises(sqlite3.IntegrityError) as exc_info:
            industry_service.remove(conn, 1)

    assert exc_info.value is exception
    mock_delete.assert_called_once_with(conn, 1)

import sqlite3
from unittest.mock import Mock, patch

import pytest

from rejected.exceptions import ResourceNotFoundError, ValidationError
from rejected.models.resume_type import ResumeType
from rejected.service import resume_type_service


@pytest.fixture
def conn():
    return Mock(spec=sqlite3.Connection)


@pytest.fixture
def resume_type():
    return Mock(
        spec=ResumeType,
        id=1,
        name="Backend",
    )


def test_list_all_returns_resume_types(conn, resume_type):
    resume_types = [resume_type]

    with patch.object(
        resume_type_service.resume_type_repository,
        "find_all",
        return_value=resume_types,
    ) as mock_find_all:
        result = resume_type_service.list_all(conn)

    assert result == resume_types
    mock_find_all.assert_called_once_with(conn)


def test_list_all_returns_empty_list(conn):
    with patch.object(
        resume_type_service.resume_type_repository,
        "find_all",
        return_value=[],
    ) as mock_find_all:
        result = resume_type_service.list_all(conn)

    assert result == []
    mock_find_all.assert_called_once_with(conn)


def test_create_returns_resume_type(conn, resume_type):
    with (
        patch.object(
            resume_type_service.resume_type_repository,
            "find_by_name",
            return_value=None,
        ) as mock_find_by_name,
        patch.object(
            resume_type_service.resume_type_repository,
            "insert",
            return_value=resume_type,
        ) as mock_insert,
    ):
        result = resume_type_service.create(conn, "  Backend  ")

    assert result is resume_type

    mock_find_by_name.assert_called_once_with(conn, "Backend")
    mock_insert.assert_called_once_with(conn, "Backend")


def test_create_raises_validation_error_for_duplicate_name(conn, resume_type):
    with (
        patch.object(
            resume_type_service.resume_type_repository,
            "find_by_name",
            return_value=resume_type,
        ) as mock_find_by_name,
        patch.object(
            resume_type_service.resume_type_repository,
            "insert",
        ) as mock_insert,
    ):
        with pytest.raises(ValidationError, match="already exists"):
            resume_type_service.create(conn, "Backend")

    mock_find_by_name.assert_called_once_with(conn, "Backend")
    mock_insert.assert_not_called()


@pytest.mark.parametrize("name", ["", " ", "   "])
def test_create_raises_validation_error_for_empty_name(conn, name):
    with (
        patch.object(
            resume_type_service.resume_type_repository,
            "find_by_name",
        ) as mock_find_by_name,
        patch.object(
            resume_type_service.resume_type_repository,
            "insert",
        ) as mock_insert,
    ):
        with pytest.raises(
            ValidationError,
            match="Resume type name cannot be empty",
        ):
            resume_type_service.create(conn, name)

    mock_find_by_name.assert_not_called()
    mock_insert.assert_not_called()


def test_create_raises_runtime_error_when_insert_returns_none(conn):
    with (
        patch.object(
            resume_type_service.resume_type_repository,
            "find_by_name",
            return_value=None,
        ),
        patch.object(
            resume_type_service.resume_type_repository,
            "insert",
            return_value=None,
        ) as mock_insert,
    ):
        with pytest.raises(
            RuntimeError,
            match="Failed to create resume type",
        ):
            resume_type_service.create(conn, "Backend")

    mock_insert.assert_called_once_with(conn, "Backend")


def test_update_returns_updated_resume_type(conn):
    updated_resume_type = Mock(
        spec=ResumeType,
        id=1,
        name="Data",
    )

    with (
        patch.object(
            resume_type_service.resume_type_repository,
            "find_by_name",
            return_value=None,
        ) as mock_find_by_name,
        patch.object(
            resume_type_service.resume_type_repository,
            "update",
            return_value=updated_resume_type,
        ) as mock_update,
    ):
        result = resume_type_service.update(conn, 1, "  Data  ")

    assert result is updated_resume_type

    mock_find_by_name.assert_called_once_with(conn, "Data")
    mock_update.assert_called_once_with(conn, 1, "Data")


def test_update_allows_existing_name_for_same_resume_type(conn, resume_type):
    with (
        patch.object(
            resume_type_service.resume_type_repository,
            "find_by_name",
            return_value=resume_type,
        ) as mock_find_by_name,
        patch.object(
            resume_type_service.resume_type_repository,
            "update",
            return_value=resume_type,
        ) as mock_update,
    ):
        result = resume_type_service.update(conn, 1, "Backend")

    assert result is resume_type

    mock_find_by_name.assert_called_once_with(conn, "Backend")
    mock_update.assert_called_once_with(conn, 1, "Backend")


def test_update_raises_validation_error_for_duplicate_name(conn):
    existing_resume_type = Mock(
        spec=ResumeType,
        id=2,
        name="Data",
    )

    with (
        patch.object(
            resume_type_service.resume_type_repository,
            "find_by_name",
            return_value=existing_resume_type,
        ) as mock_find_by_name,
        patch.object(
            resume_type_service.resume_type_repository,
            "update",
        ) as mock_update,
    ):
        with pytest.raises(ValidationError, match="already exists"):
            resume_type_service.update(conn, 1, "Data")

    mock_find_by_name.assert_called_once_with(conn, "Data")
    mock_update.assert_not_called()


@pytest.mark.parametrize("name", ["", " ", "   "])
def test_update_raises_validation_error_for_empty_name(conn, name):
    with (
        patch.object(
            resume_type_service.resume_type_repository,
            "find_by_name",
        ) as mock_find_by_name,
        patch.object(
            resume_type_service.resume_type_repository,
            "update",
        ) as mock_update,
    ):
        with pytest.raises(
            ValidationError,
            match="Resume type name cannot be empty",
        ):
            resume_type_service.update(conn, 1, name)

    mock_find_by_name.assert_not_called()
    mock_update.assert_not_called()


def test_update_raises_resource_not_found_for_missing_resume_type(conn):
    with (
        patch.object(
            resume_type_service.resume_type_repository,
            "find_by_name",
            return_value=None,
        ),
        patch.object(
            resume_type_service.resume_type_repository,
            "update",
            return_value=None,
        ) as mock_update,
    ):
        with pytest.raises(
            ResourceNotFoundError,
            match="No resume type found",
        ):
            resume_type_service.update(conn, 999, "Backend")

    mock_update.assert_called_once_with(conn, 999, "Backend")


def test_remove_returns_true(conn):
    with patch.object(
        resume_type_service.resume_type_repository,
        "delete",
        return_value=True,
    ) as mock_delete:
        result = resume_type_service.remove(conn, 1)

    assert result is True
    mock_delete.assert_called_once_with(conn, 1)


def test_remove_raises_resource_not_found_for_missing_resume_type(conn):
    with patch.object(
        resume_type_service.resume_type_repository,
        "delete",
        return_value=False,
    ) as mock_delete:
        with pytest.raises(
            ResourceNotFoundError,
            match="No resume type found",
        ):
            resume_type_service.remove(conn, 999)

    mock_delete.assert_called_once_with(conn, 999)


@pytest.mark.parametrize(
    "name, expected_name",
    [
        ("Backend", "Backend"),
        ("backend", "backend"),
        ("BACKEND", "BACKEND"),
        ("  Backend  ", "Backend"),
        ("\tBackend\n", "Backend"),
        ("Data Engineering", "Data Engineering"),
        ("  Data Engineering  ", "Data Engineering"),
        ("Data  Engineering", "Data  Engineering"),
    ],
)
def test_normalize_name_returns_normalized_name(name, expected_name):
    assert resume_type_service.normalize_name(name) == expected_name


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
        match="Resume type name cannot be empty",
    ):
        resume_type_service.normalize_name(name)


def test_remove_raises_validation_error_for_referenced_resume_type(conn):
    exception = sqlite3.IntegrityError("FOREIGN KEY constraint failed")
    exception.sqlite_errorcode = sqlite3.SQLITE_CONSTRAINT_FOREIGNKEY

    with patch.object(
        resume_type_service.resume_type_repository,
        "delete",
        side_effect=exception,
    ) as mock_delete:
        with pytest.raises(
            ValidationError,
            match="referenced by one or more applications",
        ):
            resume_type_service.remove(conn, 1)

    mock_delete.assert_called_once_with(conn, 1)


def test_remove_reraises_non_foreign_key_integrity_error(conn):
    exception = sqlite3.IntegrityError("NOT NULL constraint failed")
    exception.sqlite_errorcode = sqlite3.SQLITE_CONSTRAINT_NOTNULL

    with patch.object(
        resume_type_service.resume_type_repository,
        "delete",
        side_effect=exception,
    ) as mock_delete:
        with pytest.raises(sqlite3.IntegrityError) as exc_info:
            resume_type_service.remove(conn, 1)

    assert exc_info.value is exception
    mock_delete.assert_called_once_with(conn, 1)

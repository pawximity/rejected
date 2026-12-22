from datetime import datetime
from unittest.mock import patch

import pytest
from mcp.server.mcpserver.exceptions import ToolError

from rejected.exceptions import ResourceNotFoundError, ValidationError
from rejected.mcp_server import resume_types
from rejected.models.resume_type import ResumeType


@pytest.fixture
def resume_type():
    return ResumeType(
        id=1,
        name="Backend",
        created_at=datetime(2026, 12, 20),
        updated_at=datetime(2026, 12, 20),
    )


def test_add_resume_type(db_conn, resume_type):
    with (
        patch.object(resume_types, "transaction") as transaction,
        patch.object(
            resume_types.resume_type_service,
            "create",
            return_value=resume_type,
        ) as create,
    ):
        transaction.return_value.__enter__.return_value = db_conn

        result = resume_types.add("Backend")

        assert result == resume_type

        transaction.assert_called_once_with()
        create.assert_called_once_with(db_conn, "Backend")


@pytest.mark.parametrize(
    "exception",
    [
        ValidationError("Resume type already exists"),
        ValidationError("Resume type name cannot be empty"),
    ],
)
def test_add_resume_type_service_error(db_conn, exception):
    with (
        patch.object(resume_types, "transaction") as transaction,
        patch.object(
            resume_types.resume_type_service,
            "create",
            side_effect=exception,
        ),
    ):
        transaction.return_value.__enter__.return_value = db_conn

        with pytest.raises(ToolError) as exc_info:
            resume_types.add("Backend")

        assert str(exc_info.value) == str(exception)


def test_add_resume_type_unexpected_error(db_conn):
    with (
        patch.object(resume_types, "transaction") as transaction,
        patch.object(
            resume_types.resume_type_service,
            "create",
            side_effect=RuntimeError("Unexpected database error"),
        ),
    ):
        transaction.return_value.__enter__.return_value = db_conn

        with pytest.raises(ToolError) as exc_info:
            resume_types.add("Backend")

        assert str(exc_info.value) == "Unable to create resume type."


def test_list_resume_types(db_conn, resume_type):
    with (
        patch.object(resume_types, "transaction") as transaction,
        patch.object(
            resume_types.resume_type_service,
            "list_all",
            return_value=[resume_type],
        ) as list_all,
    ):
        transaction.return_value.__enter__.return_value = db_conn

        result = resume_types.list()

        assert result == [resume_type]

        transaction.assert_called_once_with()
        list_all.assert_called_once_with(db_conn)


def test_list_resume_types_empty(db_conn):
    with (
        patch.object(resume_types, "transaction") as transaction,
        patch.object(
            resume_types.resume_type_service,
            "list_all",
            return_value=[],
        ) as list_all,
    ):
        transaction.return_value.__enter__.return_value = db_conn

        result = resume_types.list()

        assert result == []

        list_all.assert_called_once_with(db_conn)


def test_list_resume_types_unexpected_error(db_conn):
    with (
        patch.object(resume_types, "transaction") as transaction,
        patch.object(
            resume_types.resume_type_service,
            "list_all",
            side_effect=RuntimeError("Unexpected database error"),
        ),
    ):
        transaction.return_value.__enter__.return_value = db_conn

        with pytest.raises(ToolError) as exc_info:
            resume_types.list()

        assert str(exc_info.value) == "Unable to list resume types."


def test_update_resume_type(db_conn, resume_type):
    resume_type.name = "Data Engineering"

    with (
        patch.object(resume_types, "transaction") as transaction,
        patch.object(
            resume_types.resume_type_service,
            "update",
            return_value=resume_type,
        ) as update,
    ):
        transaction.return_value.__enter__.return_value = db_conn

        result = resume_types.update(1, "Data Engineering")

        assert result == resume_type

        transaction.assert_called_once_with()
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
        ValidationError("Resume type name cannot be empty"),
    ],
)
def test_update_resume_type_service_error(db_conn, exception):
    with (
        patch.object(resume_types, "transaction") as transaction,
        patch.object(
            resume_types.resume_type_service,
            "update",
            side_effect=exception,
        ),
    ):
        transaction.return_value.__enter__.return_value = db_conn

        with pytest.raises(ToolError) as exc_info:
            resume_types.update(1, "Data Engineering")

        assert str(exc_info.value) == str(exception)


def test_update_resume_type_unexpected_error(db_conn):
    with (
        patch.object(resume_types, "transaction") as transaction,
        patch.object(
            resume_types.resume_type_service,
            "update",
            side_effect=RuntimeError("Unexpected database error"),
        ),
    ):
        transaction.return_value.__enter__.return_value = db_conn

        with pytest.raises(ToolError) as exc_info:
            resume_types.update(1, "Data Engineering")

        assert str(exc_info.value) == "Unable to update resume type."


def test_remove_resume_type(db_conn):
    with (
        patch.object(resume_types, "transaction") as transaction,
        patch.object(
            resume_types.resume_type_service,
            "remove",
            return_value=True,
        ) as remove,
    ):
        transaction.return_value.__enter__.return_value = db_conn

        resume_types.remove(1)

        transaction.assert_called_once_with()
        remove.assert_called_once_with(db_conn, 1)


@pytest.mark.parametrize(
    "exception",
    [
        ResourceNotFoundError("Resume type not found"),
        ValidationError("Resume type is referenced by applications"),
    ],
)
def test_remove_resume_type_service_error(db_conn, exception):
    with (
        patch.object(resume_types, "transaction") as transaction,
        patch.object(
            resume_types.resume_type_service,
            "remove",
            side_effect=exception,
        ),
    ):
        transaction.return_value.__enter__.return_value = db_conn

        with pytest.raises(ToolError) as exc_info:
            resume_types.remove(1)

        assert str(exc_info.value) == str(exception)


def test_remove_resume_type_unexpected_error(db_conn):
    with (
        patch.object(resume_types, "transaction") as transaction,
        patch.object(
            resume_types.resume_type_service,
            "remove",
            side_effect=RuntimeError("Unexpected database error"),
        ),
    ):
        transaction.return_value.__enter__.return_value = db_conn

        with pytest.raises(ToolError) as exc_info:
            resume_types.remove(1)

        assert str(exc_info.value) == "Unable to remove resume type."

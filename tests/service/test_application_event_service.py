import sqlite3
from unittest.mock import Mock, patch

import pytest

from rejected.exceptions import ResourceNotFoundError, ValidationError
from rejected.models.application import Application
from rejected.models.application_event import ApplicationEvent
from rejected.models.application_event_types import ApplicationEventType
from rejected.service import application_event_service


@pytest.fixture
def conn():
    return Mock(spec=sqlite3.Connection)


@pytest.fixture
def application():
    return Mock(
        spec=Application,
        id=1,
        company="Oracle",
        role="Software Engineer",
    )


@pytest.fixture
def application_event():
    return Mock(spec=ApplicationEvent)


def test_list_all_returns_events(conn, application_event):
    events = [application_event]

    with patch.object(
        application_event_service.application_event_repository,
        "find_all",
        return_value=events,
    ) as mock_find_all:
        result = application_event_service.list_all(conn)

    assert result == events
    mock_find_all.assert_called_once_with(conn)


def test_list_all_returns_empty_list(conn):
    with patch.object(
        application_event_service.application_event_repository,
        "find_all",
        return_value=[],
    ) as mock_find_all:
        result = application_event_service.list_all(conn)

    assert result == []
    mock_find_all.assert_called_once_with(conn)


def test_list_by_company_returns_events(conn, application_event):
    events = [application_event]

    with patch.object(
        application_event_service.application_event_repository,
        "find_by_company",
        return_value=events,
    ) as mock_find_by_company:
        result = application_event_service.list_by_company(conn, "Oracle")

    assert result == events
    mock_find_by_company.assert_called_once_with(conn, "Oracle")


def test_list_by_company_returns_empty_list(conn):
    with patch.object(
        application_event_service.application_event_repository,
        "find_by_company",
        return_value=[],
    ) as mock_find_by_company:
        result = application_event_service.list_by_company(conn, "Oracle")

    assert result == []
    mock_find_by_company.assert_called_once_with(conn, "Oracle")


def test_create_returns_application_event(conn, application, application_event):
    with (
        patch.object(
            application_event_service.application_repository,
            "find",
            return_value=application,
        ) as mock_find,
        patch.object(
            application_event_service.application_event_repository,
            "insert",
            return_value=application_event,
        ) as mock_insert,
    ):
        result = application_event_service.create(
            conn,
            1,
            "rejected",
            "12/05/2026",
            "Received rejection email",
        )

    assert result is application_event

    mock_find.assert_called_once_with(conn, 1)
    mock_insert.assert_called_once_with(
        conn,
        1,
        "REJECTED",
        "2026-12-05",
        "Received rejection email",
    )


def test_create_without_notes(conn, application, application_event):
    with (
        patch.object(
            application_event_service.application_repository,
            "find",
            return_value=application,
        ),
        patch.object(
            application_event_service.application_event_repository,
            "insert",
            return_value=application_event,
        ) as mock_insert,
    ):
        result = application_event_service.create(
            conn, 1, "REJECTED", "12/05/2026", None
        )

    assert result is application_event

    mock_insert.assert_called_once_with(
        conn,
        1,
        "REJECTED",
        "2026-12-05",
        None,
    )


def test_create_raises_validation_error_for_invalid_date(conn):
    with (
        patch.object(
            application_event_service.application_repository,
            "find",
        ) as mock_find,
        patch.object(
            application_event_service.application_event_repository,
            "insert",
        ) as mock_insert,
    ):
        with pytest.raises(ValidationError, match="Invalid date"):
            application_event_service.create(conn, 1, "REJECTED", "invalid-date", None)

    mock_find.assert_not_called()
    mock_insert.assert_not_called()


def test_create_raises_validation_error_for_invalid_event_type(conn):
    with (
        patch.object(
            application_event_service.application_repository,
            "find",
        ) as mock_find,
        patch.object(
            application_event_service.application_event_repository,
            "insert",
        ) as mock_insert,
    ):
        with pytest.raises(ValidationError, match="Invalid event type"):
            application_event_service.create(
                conn, 1, "INVALID_EVENT", "12/05/2026", None
            )

    mock_find.assert_not_called()
    mock_insert.assert_not_called()


def test_create_raises_resource_not_found_for_missing_application(conn):
    with (
        patch.object(
            application_event_service.application_repository,
            "find",
            return_value=None,
        ) as mock_find,
        patch.object(
            application_event_service.application_event_repository,
            "insert",
        ) as mock_insert,
    ):
        with pytest.raises(
            ResourceNotFoundError,
            match="Application not found",
        ):
            application_event_service.create(conn, 999, "REJECTED", "12/05/2026", None)

    mock_find.assert_called_once_with(conn, 999)
    mock_insert.assert_not_called()


def test_create_raises_runtime_error_when_insert_returns_none(conn, application):
    with (
        patch.object(
            application_event_service.application_repository,
            "find",
            return_value=application,
        ),
        patch.object(
            application_event_service.application_event_repository,
            "insert",
            return_value=None,
        ) as mock_insert,
    ):
        with pytest.raises(RuntimeError, match="Failed to create"):
            application_event_service.create(conn, 1, "REJECTED", "12/05/2026", None)

    mock_insert.assert_called_once_with(
        conn,
        1,
        "REJECTED",
        "2026-12-05",
        None,
    )


def test_remove_returns_true(conn):
    with patch.object(
        application_event_service.application_event_repository,
        "delete",
        return_value=True,
    ) as mock_delete:
        result = application_event_service.remove(conn, 1)

    assert result is True
    mock_delete.assert_called_once_with(conn, 1)


def test_remove_raises_resource_not_found_for_missing_event(conn):
    with patch.object(
        application_event_service.application_event_repository,
        "delete",
        return_value=False,
    ) as mock_delete:
        with pytest.raises(
            ResourceNotFoundError,
            match="No event found",
        ):
            application_event_service.remove(conn, 999)

    mock_delete.assert_called_once_with(conn, 999)


@pytest.mark.parametrize("event_type", list(ApplicationEventType))
def test_normalize_event_type_returns_enum(event_type):
    result = application_event_service.normalize_event_type(event_type.value)

    assert result is event_type


@pytest.mark.parametrize(
    "input_event_type",
    [
        "REJECTED",
        "rejected",
        "Rejected",
        "  REJECTED  ",
        "  rejected  ",
        "\trejected\n",
    ],
)
def test_normalize_event_type_handles_case_and_whitespace(
    input_event_type,
):
    result = application_event_service.normalize_event_type(input_event_type)

    assert result is ApplicationEventType.REJECTED


@pytest.mark.parametrize(
    "input_event_type",
    [
        "",
        " ",
        "INVALID_EVENT",
        "REJECTEDD",
    ],
)
def test_normalize_event_type_raises_validation_error(
    input_event_type,
):
    with pytest.raises(ValidationError, match="Invalid event type"):
        application_event_service.normalize_event_type(input_event_type)

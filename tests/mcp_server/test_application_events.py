from datetime import datetime
from unittest.mock import patch

import pytest
from mcp.server.mcpserver.exceptions import ToolError

from rejected.exceptions import ResourceNotFoundError, ValidationError
from rejected.mcp_server import application_events
from rejected.models.application_event import ApplicationEvent
from rejected.models.application_event_types import ApplicationEventType


@pytest.fixture
def application_event():
    return ApplicationEvent(
        id=1,
        application_id=1,
        event_type=ApplicationEventType.REJECTED,
        occurred_at=datetime(2026, 12, 20),
        notes="Received rejection email",
        created_at=datetime(2026, 12, 20),
        updated_at=datetime(2026, 12, 20),
    )


def test_add_application_event(db_conn, application_event):
    with (
        patch.object(application_events, "transaction") as transaction,
        patch.object(
            application_events.application_event_service,
            "create",
            return_value=application_event,
        ) as create,
    ):
        transaction.return_value.__enter__.return_value = db_conn

        result = application_events.add(
            application_id=1,
            event_type="REJECTED",
            occurred_at="12/20/2026",
            notes="Received rejection email",
        )

        assert result == application_event

        transaction.assert_called_once_with()

        create.assert_called_once_with(
            db_conn,
            1,
            "REJECTED",
            "12/20/2026",
            "Received rejection email",
        )


def test_add_application_event_without_notes(db_conn, application_event):
    application_event.notes = None

    with (
        patch.object(application_events, "transaction") as transaction,
        patch.object(
            application_events.application_event_service,
            "create",
            return_value=application_event,
        ) as create,
    ):
        transaction.return_value.__enter__.return_value = db_conn

        result = application_events.add(
            application_id=1,
            event_type="REJECTED",
            occurred_at="12/20/2026",
        )

        assert result == application_event

        create.assert_called_once_with(
            db_conn,
            1,
            "REJECTED",
            "12/20/2026",
            None,
        )


@pytest.mark.parametrize(
    "exception",
    [
        ResourceNotFoundError("Application not found"),
        ValidationError("Invalid event type"),
    ],
)
def test_add_application_event_service_error(db_conn, exception):
    with (
        patch.object(application_events, "transaction") as transaction,
        patch.object(
            application_events.application_event_service,
            "create",
            side_effect=exception,
        ),
    ):
        transaction.return_value.__enter__.return_value = db_conn

        with pytest.raises(ToolError) as exc_info:
            application_events.add(
                application_id=1,
                event_type="REJECTED",
                occurred_at="12/20/2026",
            )

        assert str(exc_info.value) == str(exception)


def test_add_application_event_unexpected_error(db_conn):
    with (
        patch.object(application_events, "transaction") as transaction,
        patch.object(
            application_events.application_event_service,
            "create",
            side_effect=RuntimeError("Unexpected database error"),
        ),
    ):
        transaction.return_value.__enter__.return_value = db_conn

        with pytest.raises(ToolError) as exc_info:
            application_events.add(
                application_id=1,
                event_type="REJECTED",
                occurred_at="12/20/2026",
            )

        assert str(exc_info.value) == "Unable to create application event."


def test_list_application_events(db_conn, application_event):
    with (
        patch.object(application_events, "transaction") as transaction,
        patch.object(
            application_events.application_event_service,
            "list_all",
            return_value=[application_event],
        ) as list_all,
    ):
        transaction.return_value.__enter__.return_value = db_conn

        result = application_events.list()

        assert result == [application_event]

        transaction.assert_called_once_with()
        list_all.assert_called_once_with(db_conn)


def test_list_application_events_empty(db_conn):
    with (
        patch.object(application_events, "transaction") as transaction,
        patch.object(
            application_events.application_event_service,
            "list_all",
            return_value=[],
        ) as list_all,
    ):
        transaction.return_value.__enter__.return_value = db_conn

        result = application_events.list()

        assert result == []
        list_all.assert_called_once_with(db_conn)


def test_list_application_events_unexpected_error(db_conn):
    with (
        patch.object(application_events, "transaction") as transaction,
        patch.object(
            application_events.application_event_service,
            "list_all",
            side_effect=RuntimeError("Unexpected database error"),
        ),
    ):
        transaction.return_value.__enter__.return_value = db_conn

        with pytest.raises(ToolError) as exc_info:
            application_events.list()

        assert str(exc_info.value) == "Unable to list application events."

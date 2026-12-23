from unittest.mock import Mock, patch

import pytest

from rejected.cli import application_events
from rejected.exceptions import (
    ResourceNotFoundError,
    ValidationError,
)


def test_add_application_event(cli_runner, db_conn):
    event = Mock(id=1)

    with (
        patch.object(application_events, "transaction") as tx,
        patch.object(
            application_events.application_event_service,
            "create",
            return_value=event,
        ) as create,
    ):
        tx.return_value.__enter__.return_value = db_conn

        result = cli_runner.invoke(
            application_events.app,
            [
                "add",
                "1",
                "REJECTED",
                "12/16/2026",
            ],
        )

    assert result.exit_code == 0
    assert "Successfully created application event" in result.output

    create.assert_called_once_with(
        db_conn,
        1,
        "REJECTED",
        "12/16/2026",
        None,
    )


def test_add_rejects_invalid_application_id(cli_runner):
    with patch.object(application_events, "transaction") as tx:
        result = cli_runner.invoke(
            application_events.app,
            [
                "add",
                "abc",
                "REJECTED",
                "12/16/2026",
            ],
        )

    assert result.exit_code == 2
    tx.assert_not_called()


@pytest.mark.parametrize(
    "exception",
    [
        ResourceNotFoundError("Application not found"),
        ValidationError("Invalid event type"),
    ],
)
def test_add_handles_service_errors(cli_runner, db_conn, exception):
    with (
        patch.object(application_events, "transaction") as tx,
        patch.object(
            application_events.application_event_service,
            "create",
            side_effect=exception,
        ),
    ):
        tx.return_value.__enter__.return_value = db_conn

        result = cli_runner.invoke(
            application_events.app,
            [
                "add",
                "1",
                "REJECTED",
                "12/16/2026",
            ],
        )
        print("Output:", repr(result.output))
        print("Exception:", repr(result.exception))

    assert result.exit_code == 1
    assert str(exception) in result.output


def test_list_application_events(cli_runner, db_conn):
    events = [
        Mock(
            id=1,
            application_id=10,
            event_type="RECRUITER_RESPONSE",
            occurred_at="2026-12-16",
            notes="Recruiter reached out",
        ),
        Mock(
            id=2,
            application_id=10,
            event_type="REJECTED",
            occurred_at="2026-12-20",
            notes="Received rejection email",
        ),
    ]

    with (
        patch.object(application_events, "transaction") as tx,
        patch.object(
            application_events.application_event_service,
            "list_all",
            return_value=events,
        ) as list_all,
    ):
        tx.return_value.__enter__.return_value = db_conn

        result = cli_runner.invoke(
            application_events.app,
            ["list"],
        )

    assert result.exit_code == 0
    assert "RECRUITER_RESPONSE" in result.output
    assert "REJECTED" in result.output

    list_all.assert_called_once_with(db_conn)


def test_list_application_events_empty(cli_runner, db_conn):
    with (
        patch.object(application_events, "transaction") as tx,
        patch.object(
            application_events.application_event_service,
            "list_all",
            return_value=[],
        ) as list_all,
    ):
        tx.return_value.__enter__.return_value = db_conn

        result = cli_runner.invoke(
            application_events.app,
            ["list"],
        )

    assert result.exit_code == 0

    list_all.assert_called_once_with(db_conn)

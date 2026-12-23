import typer
from rich.console import Console
from rich.table import Table

from rejected.database.connection import transaction
from rejected.exceptions import RejectedError
from rejected.service import application_event_service

app = typer.Typer()
console = Console()


@app.command()
def add(
    application_id: int,
    event_type: str,
    occurred_at: str,
    notes: str | None = None,
):
    try:
        with transaction() as conn:
            application_event = application_event_service.create(
                conn, application_id, event_type, occurred_at, notes
            )
    except RejectedError as e:
        console.print(f"Error: {e}", style="red", markup=False)
        raise typer.Exit(code=1) from e

    console.print("Successfully created application event", application_event.id)


@app.command()
def list():
    try:
        with transaction() as conn:
            application_events = application_event_service.list_all(conn)
    except RejectedError as e:
        console.print(f"Error: {e}", style="red", markup=False)
        raise typer.Exit(code=1) from e

    table = Table(title="Application Events")
    table.add_column("ID")
    table.add_column("Application ID")
    table.add_column("Event Type")
    table.add_column("Occurred At")
    table.add_column("Notes")

    for application_event in application_events:
        table.add_row(
            str(application_event.id),
            str(application_event.application_id),
            application_event.event_type,
            (
                application_event.occurred_at
                if application_event.occurred_at is not None
                else "[dim]—[/dim]"
            ),
            application_event.notes,
        )

    console.print(table)

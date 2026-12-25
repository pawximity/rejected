import typer
from rich.console import Console
from rich.table import Table

from rejected.database.connection import transaction
from rejected.exceptions import RejectedError
from rejected.service import application_service

app = typer.Typer()
console = Console()


@app.command()
def add(
    company: str,
    role: str,
    resume_type: str,
    applied_at: str | None = None,
    source: str = "other",
    industry: str | None = None,
):
    try:
        with transaction() as conn:
            application = application_service.create(
                conn, company, role, applied_at, resume_type, source, industry
            )
    except RejectedError as e:
        console.print(f"Error: {e}", style="red", markup=False)
        raise typer.Exit(code=1) from e

    console.print("Successfully created application", application.id)


@app.command()
def list():
    try:
        with transaction() as conn:
            applications = application_service.list_all(conn)
    except RejectedError as e:
        console.print(f"Error: {e}", style="red", markup=False)
        raise typer.Exit(code=1) from e

    table = Table(title="Applications")
    table.add_column("ID")
    table.add_column("Company")
    table.add_column("Role")
    table.add_column("Applied")
    table.add_column("Resume Type ID")
    table.add_column("Industry ID")

    for application in applications:
        table.add_row(
            str(application.id),
            application.company,
            application.role,
            (
                application.applied_at
                if application.applied_at is not None
                else "[dim]—[/dim]"
            ),
            str(application.resume_type_id or "-"),
            str(application.industry_id or "-"),
        )

    console.print(table)


@app.command()
def remove(application_id: int):
    try:
        with transaction() as conn:
            application_service.remove(conn, application_id)
    except RejectedError as e:
        console.print(f"Error: {e}", style="red", markup=False)
        raise typer.Exit(code=1) from e

    console.print("Successfully removed application", application_id)


@app.command()
def update(
    application_id: int,
    company: str,
    role: str,
    resume_type: str,
    applied_at: str | None = None,
    source: str = "other",
    industry: str | None = None,
):
    try:
        with transaction() as conn:
            updated_application = application_service.update(
                conn,
                application_id,
                company,
                role,
                applied_at,
                resume_type,
                source,
                industry,
            )
    except RejectedError as e:
        console.print(f"Error: {e}", style="red", markup=False)
        raise typer.Exit(code=1) from e

    console.print("Successfully updated application", updated_application.id)

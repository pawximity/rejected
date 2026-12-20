import typer
from rich.console import Console
from rich.table import Table

from rejected.database.connection import transaction
from rejected.exceptions import RejectedError
from rejected.service import resume_type_service

app = typer.Typer()
console = Console()


@app.command()
def add(resume_type_name: str):
    try:
        with transaction() as conn:
            resume_type = resume_type_service.create(conn, resume_type_name)
    except RejectedError as e:
        console.print(f"Error: {e}", style="red", markup=False)
        raise typer.Exit(code=1) from e

    console.print("Successfully created resume type", resume_type.id)


@app.command()
def list():
    try:
        with transaction() as conn:
            resume_types = resume_type_service.list_all(conn)
    except RejectedError as e:
        console.print(f"Error: {e}", style="red", markup=False)
        raise typer.Exit(code=1) from e

    table = Table(title="Resume Types")
    table.add_column("ID")
    table.add_column("Name")

    for resume_type in resume_types:
        table.add_row(
            str(resume_type.id),
            resume_type.name,
        )

    console.print(table)


@app.command()
def remove(resume_type_id: int):
    try:
        with transaction() as conn:
            resume_type_service.remove(conn, resume_type_id)
    except RejectedError as e:
        console.print(f"Error: {e}", style="red", markup=False)
        raise typer.Exit(code=1) from e

    console.print("Successfully removed resume type", resume_type_id)


@app.command()
def update(resume_type_id: int, resume_type_name: str):
    try:
        with transaction() as conn:
            updated_resume_type = resume_type_service.update(
                conn, resume_type_id, resume_type_name
            )
    except RejectedError as e:
        console.print(f"Error: {e}", style="red", markup=False)
        raise typer.Exit(code=1) from e

    console.print("Successfully updated resume type", updated_resume_type.id)

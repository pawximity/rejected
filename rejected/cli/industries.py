import typer
from rich.console import Console
from rich.table import Table

from rejected.database.connection import transaction
from rejected.exceptions import RejectedError
from rejected.service import industry_service

app = typer.Typer()
console = Console()


@app.command()
def add(industry_name: str):
    try:
        with transaction() as conn:
            industry = industry_service.create(conn, industry_name)
    except RejectedError as e:
        console.print(f"Error: {e}", style="red", markup=False)
        raise typer.Exit(code=1) from e

    console.print("Successfully created industry", industry.id)


@app.command()
def list():
    try:
        with transaction() as conn:
            industries = industry_service.list_all(conn)
    except RejectedError as e:
        console.print(f"Error: {e}", style="red", markup=False)
        raise typer.Exit(code=1) from e

    table = Table(title="Industries")
    table.add_column("ID")
    table.add_column("Name")

    for industry in industries:
        table.add_row(
            str(industry.id),
            industry.name,
        )

    console.print(table)


@app.command()
def remove(industry_id: int):
    try:
        with transaction() as conn:
            industry_service.remove(conn, industry_id)
    except RejectedError as e:
        console.print(f"Error: {e}", style="red", markup=False)
        raise typer.Exit(code=1) from e

    console.print("Successfully removed industry", industry_id)


@app.command()
def update(industry_id: int, industry_name: str):
    try:
        with transaction() as conn:
            updated_industry = industry_service.update(conn, industry_id, industry_name)
    except RejectedError as e:
        console.print(f"Error: {e}", style="red", markup=False)
        raise typer.Exit(code=1) from e

    console.print("Successfully updated industry", updated_industry.id)

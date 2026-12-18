import typer
from database import migrations
from database.connection import get_connection
from rich.console import Console

app = typer.Typer()
console = Console()


@app.command()
def run():
    conn = get_connection()
    try:
        migrations.migrate(conn)
    finally:
        conn.close()

    console.print("Database migrations completed")

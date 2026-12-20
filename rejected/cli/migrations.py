import typer
from rich.console import Console

from rejected.database import migrations
from rejected.database.connection import get_connection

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

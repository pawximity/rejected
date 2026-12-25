import typer
from rich.console import Console

from rejected.cli import (
    application_events,
    applications,
    industries,
    migrations,
    resume_types,
)

app = typer.Typer(
    name="rejected",
    help="A local job application tracker.",
    no_args_is_help=True,
)

console = Console()

app.add_typer(applications.app, name="applications")
app.add_typer(application_events.app, name="events")
app.add_typer(resume_types.app, name="resume-types")
app.add_typer(migrations.app, name="migrate")
app.add_typer(industries.app, name="industries")


REJECTED = r"""

     _ __ ___  (_) ___  ___| |_ ___  __| |
    | '__/ _ \ | |/ _ \/ __| __/ _ \/ _` |
    | | |  __/ | |  __/ (__| ||  __/ (_| |
    |_|  \___|_/ |\___|\___|\__\___|\__,_|
             |__/
    
      Tracking disappointment since 2026.
    
    """


def main():
    console.print(REJECTED, style="bold red", markup=False)
    app()


if __name__ == "__main__":
    main()

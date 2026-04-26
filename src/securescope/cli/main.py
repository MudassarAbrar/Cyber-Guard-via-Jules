"""
Main CLI entrypoint.
"""

import typer
from rich.console import Console

app = typer.Typer(help="AI-powered cybersecurity code scanner CLI tool")
console = Console()


@app.command()
def scan(path: str):
    """
    Scan a path for security vulnerabilities.
    """
    console.print(f"Scanning [bold green]{path}[/bold green]...")


if __name__ == "__main__":
    app()

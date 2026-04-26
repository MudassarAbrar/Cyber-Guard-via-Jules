import sys
from enum import Enum
from pathlib import Path
from typing import Optional

import typer
from pydantic import BaseModel
from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich.table import Table

app = typer.Typer(
    name="SecureScope",
    help="Professional security scanner CLI.",
    add_completion=False,
)
console = Console()

class Depth(str, Enum):
    quick = "quick"
    standard = "standard"
    deep = "deep"

class Focus(str, Enum):
    network = "network"
    crypto = "crypto"
    all = "all"

class Format(str, Enum):
    json = "json"
    sarif = "sarif"
    pdf = "pdf"
    table = "table"

class Severity(int, Enum):
    INFO = 0
    LOW = 1
    MEDIUM = 2
    HIGH = 3
    CRITICAL = 4

    @property
    def label(self) -> str:
        return self.name

    @property
    def color(self) -> str:
        colors = {
            Severity.INFO: "grey74",
            Severity.LOW: "blue",
            Severity.MEDIUM: "yellow",
            Severity.HIGH: "orange3",
            Severity.CRITICAL: "red",
        }
        return colors[self]

# Make fail_on enum that matches the names, but maps to the Enum values.
class FailOnSeverity(str, Enum):
    INFO = "info"
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"

    @property
    def level(self) -> Severity:
        return Severity[self.name]

MOCK_FINDINGS = [
    {"severity": Severity.CRITICAL, "engine": "Core", "location": "app/main.py:42", "type": "SQL Injection"},
    {"severity": Severity.HIGH, "engine": "Crypto", "location": "app/auth.py:12", "type": "Hardcoded Secret"},
    {"severity": Severity.MEDIUM, "engine": "Network", "location": "app/api.py:88", "type": "Insecure CORS"},
    {"severity": Severity.LOW, "engine": "Core", "location": "app/utils.py:15", "type": "Deprecated Function"},
    {"severity": Severity.INFO, "engine": "Linter", "location": "app/main.py:1", "type": "Missing Docstring"},
]

class ScanConfig(BaseModel):
    path: Path
    depth: Depth = Depth.standard
    focus: Focus = Focus.all
    format: Format = Format.table
    output: Optional[Path] = None
    fail_on: FailOnSeverity = FailOnSeverity.HIGH
    no_ai: bool = False
    language: str = "auto"

@app.command()
def version():
    """Print the version of SecureScope."""
    console.print("SecureScope version [bold green]1.0.0[/bold green]")

@app.command()
def init():
    """Create a default .securescope.yml configuration file."""
    config_file = Path(".securescope.yml")
    if config_file.exists():
        console.print("[yellow]Configuration file .securescope.yml already exists.[/yellow]")
        raise typer.Exit(code=1)

    default_config = """\
# SecureScope Configuration
scan:
  depth: standard
  focus: all
  fail_on: high
  no_ai: false
  language: auto
"""
    config_file.write_text(default_config)
    console.print("[bold green]Created default .securescope.yml configuration file.[/bold green]")

@app.command()
def scan(
    path: Path = typer.Argument(
        ...,
        exists=True,
        file_okay=True,
        dir_okay=True,
        resolve_path=True,
        help="Path to scan (file or directory)."
    ),
    depth: Depth = typer.Option(Depth.standard, "--depth", "-d", help="Scan depth."),
    focus: Focus = typer.Option(Focus.all, "--focus", "-f", help="Scan focus area."),
    format: Format = typer.Option(Format.table, "--format", "-fmt", help="Output format."),
    output: Optional[Path] = typer.Option(None, "--output", "-o", help="Output file path."),
    fail_on: FailOnSeverity = typer.Option(
        FailOnSeverity.HIGH,
        "--fail-on",
        help="Exit code 1 if findings >= this severity."
    ),
    no_ai: bool = typer.Option(False, "--no-ai", help="Skip AI engine for speed."),
    language: str = typer.Option("auto", "--language", "-l", help="Target language (auto-detect or specify)."),
):
    """Scan a project for security vulnerabilities."""
    config = ScanConfig(
        path=path,
        depth=depth,
        focus=focus,
        format=format,
        output=output,
        fail_on=fail_on,
        no_ai=no_ai,
        language=language
    )

    console.print(f"Starting [bold blue]SecureScope[/bold blue] scan on {config.path}...")

    # Simulate scanning stages with a progress bar
    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        transient=True,
    ) as progress:
        task1 = progress.add_task("Initializing engines...", total=None)
        import time
        time.sleep(0.5)
        progress.update(task1, completed=1, description="Engines initialized.")

        task2 = progress.add_task(f"Scanning ({config.depth.value} depth)...", total=None)
        time.sleep(1.0)
        progress.update(task2, completed=1, description="Scan complete.")

        task3 = progress.add_task("Analyzing results...", total=None)
        time.sleep(0.5)
        progress.update(task3, completed=1, description="Analysis complete.")

    # Mock findings (use a global for easier testing patch)
    global MOCK_FINDINGS
    findings = MOCK_FINDINGS

    # Filter or process output depending on format
    if config.format == Format.table:
        table = Table(title="Scan Findings", title_style="bold magenta")
        table.add_column("Severity", justify="left", style="bold")
        table.add_column("Engine", justify="left")
        table.add_column("File:Line", justify="left")
        table.add_column("Type", justify="left")

        max_severity = Severity.INFO

        for finding in findings:
            sev = finding["severity"]
            if sev > max_severity:
                max_severity = sev

            severity_str = f"[{sev.color}]{sev.label}[/{sev.color}]"
            table.add_row(
                severity_str,
                finding["engine"],
                finding["location"],
                finding["type"],
            )

        console.print(table)
    else:
        # Dummy implementations for other formats
        console.print(f"[green]Scan completed. Output would be formatted as {config.format.value}.[/green]")
        max_severity = max([f["severity"] for f in findings], default=Severity.INFO)

    # Write to output file if specified
    if config.output:
        config.output.write_text("Mock output data...")
        console.print(f"[green]Results written to {config.output}[/green]")

    fail_threshold = config.fail_on.level

    if max_severity >= fail_threshold:
        console.print(f"\n[bold red]Error:[/bold red] Findings met or exceeded fail-on threshold ({fail_threshold.label}).")
        raise typer.Exit(code=1)
    else:
        console.print("\n[bold green]Scan completed successfully without crossing failure threshold.[/bold green]")


if __name__ == "__main__":
    app()

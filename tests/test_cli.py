import os
from pathlib import Path

import pytest
from typer.testing import CliRunner

from cli.main import app, Severity, FailOnSeverity

runner = CliRunner()

def test_version():
    result = runner.invoke(app, ["version"])
    assert result.exit_code == 0
    assert "SecureScope version" in result.stdout

def test_init_creates_config(tmp_path, monkeypatch):
    # Change working directory to a temporary path to avoid polluting repo root
    monkeypatch.chdir(tmp_path)

    result = runner.invoke(app, ["init"])
    assert result.exit_code == 0
    assert "Created default .securescope.yml" in result.stdout

    config_file = tmp_path / ".securescope.yml"
    assert config_file.exists()
    assert "SecureScope Configuration" in config_file.read_text()

def test_init_existing_config(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)

    config_file = tmp_path / ".securescope.yml"
    config_file.write_text("existing")

    result = runner.invoke(app, ["init"])
    assert result.exit_code == 1
    assert "already exists" in result.stdout

def test_scan_exceeds_fail_on(tmp_path):
    target_dir = tmp_path / "target"
    target_dir.mkdir()

    # scan has mock findings up to CRITICAL, default fail_on is HIGH
    result = runner.invoke(app, ["scan", str(target_dir)])

    assert result.exit_code == 1
    assert "Error: Findings met or exceeded fail-on threshold" in result.stdout
    assert "Scan Findings" in result.stdout

def test_scan_no_fail(tmp_path, monkeypatch):
    target_dir = tmp_path / "target"
    target_dir.mkdir()

    import cli.main
    # Patch the mock findings so that there are no high or critical findings
    safe_findings = [
        {"severity": Severity.LOW, "engine": "Core", "location": "app/utils.py:15", "type": "Deprecated Function"},
        {"severity": Severity.INFO, "engine": "Linter", "location": "app/main.py:1", "type": "Missing Docstring"},
    ]
    monkeypatch.setattr(cli.main, "MOCK_FINDINGS", safe_findings)

    # Run scan with default fail-on (HIGH). Findings only go up to LOW.
    result = runner.invoke(app, ["scan", str(target_dir)])

    assert result.exit_code == 0
    assert "Scan completed successfully without crossing failure threshold" in result.stdout

def test_scan_with_options(tmp_path):
    target_dir = tmp_path / "target"
    target_dir.mkdir()
    output_file = tmp_path / "output.json"

    result = runner.invoke(app, [
        "scan",
        str(target_dir),
        "--depth", "quick",
        "--focus", "network",
        "--format", "json",
        "--output", str(output_file),
        "--no-ai"
    ])

    # Since we use JSON format, it will still exit 1 because of fail-on HIGH and finding CRITICAL
    assert result.exit_code == 1
    assert "Scan completed. Output would be formatted as json." in result.stdout
    assert "Results written to" in result.stdout
    assert output_file.exists()
    assert output_file.read_text() == "Mock output data..."

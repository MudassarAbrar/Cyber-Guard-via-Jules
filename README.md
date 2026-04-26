# SecureScope

AI-powered cybersecurity code scanner CLI tool.

## Directory Structure

* `src/securescope/` - Main package
  * `engines/` - Multi-engine analysis pipeline modules (static, semantic AI, taint, network, crypto, supply-chain)
  * `parsers/` - Code and configuration parsing logic
  * `intelligence/` - AI and threat intelligence integration
  * `report/` - Result generation and formatting
  * `cli/` - Command-line interface logic using Typer
* `tests/` - Test suite (unit, integration, end-to-end)
* `config/` - Configuration templates and schema definitions
* `scripts/` - Utility and automation scripts
* `.github/workflows/` - CI/CD pipelines (GitHub Actions)

## Setup

1. Install Poetry
2. Run `poetry install`
3. Run `poetry run securescope --help`

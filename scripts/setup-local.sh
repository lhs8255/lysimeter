#!/usr/bin/env bash
#
# One-shot local setup for the lysimeter project.
# Creates a virtual environment, installs the package with dev tools,
# and runs the test suite with coverage.
#
# Usage:
#   ./scripts/setup-local.sh
#
set -euo pipefail

cd "$(dirname "$0")/.."

PYTHON="${PYTHON:-python3}"

echo "==> Creating virtual environment (.venv)"
"$PYTHON" -m venv .venv

# shellcheck disable=SC1091
source .venv/bin/activate

echo "==> Upgrading pip"
python -m pip install --upgrade pip

echo "==> Installing lysimeter with dev dependencies"
pip install -e ".[dev]"

echo "==> Running test suite with coverage"
pytest

echo
echo "Done. Activate the environment any time with:  source .venv/bin/activate"

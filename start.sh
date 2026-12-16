#!/bin/bash
# AI-First Browser Launcher
# Launch the browser with AI automation support

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
VENV_DIR="${SCRIPT_DIR}/.venv"
PYTHON="${VENV_DIR}/bin/python"
PIP="${VENV_DIR}/bin/pip"

# Check for virtual environment
if [ ! -d "$VENV_DIR" ]; then
    echo "Creating virtual environment..."
    python3 -m venv "$VENV_DIR"
fi

# Install dependencies if needed
if ! "${PYTHON}" -c "import PyQt6" 2>/dev/null; then
    echo "Installing dependencies..."
    "${PIP}" install -r "${SCRIPT_DIR}/requirements.txt"
fi

# Launch the browser
echo "Starting AI-First Browser..."
exec "${PYTHON}" "${SCRIPT_DIR}/main.py"

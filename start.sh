#!/bin/bash
# AI-First Browser Launcher
# Launch the browser with AI automation support

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
VENV_DIR="${SCRIPT_DIR}/.venv"

# Check for virtual environment
if [ ! -d "$VENV_DIR" ]; then
    echo "Creating virtual environment..."
    python3 -m venv "$VENV_DIR"
fi

PYTHON="${VENV_DIR}/bin/python"
if [ ! -x "$PYTHON" ]; then
    echo "Virtual environment is missing its Python executable: $PYTHON" >&2
    exit 1
fi

# Install the application and its runtime dependencies if needed.
if ! "$PYTHON" -c '
import aiohttp, bs4
from PyQt6.QtWebEngineCore import QWebEnginePage
from PyQt6.QtWebEngineWidgets import QWebEngineView
' 2>/dev/null; then
    echo "Installing dependencies..."
    if ! "$PYTHON" -m pip --version >/dev/null 2>&1; then
        if ! "$PYTHON" -m ensurepip --upgrade; then
            echo "Could not bootstrap pip in .venv. Recreate the environment as your user (do not use sudo)." >&2
            exit 1
        fi
    fi
    "$PYTHON" -m pip install -e "${SCRIPT_DIR}"
fi

echo "Starting AI-First Browser..."
exec "$PYTHON" "${SCRIPT_DIR}/main.py"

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

# Activate virtual environment
source "$VENV_DIR/bin/activate"

# Install the application and its runtime dependencies if needed.
if ! python3 -c '
import aiohttp, bs4
from PyQt6.QtWebEngineCore import QWebEnginePage
from PyQt6.QtWebEngineWidgets import QWebEngineView
' 2>/dev/null; then
    echo "Installing dependencies..."
    python3 -m pip install -e "${SCRIPT_DIR}"
fi

echo "Starting AI-First Browser..."
exec python3 "${SCRIPT_DIR}/main.py"

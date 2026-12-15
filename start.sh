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

if [ "${#AI_BROWSER_API_TOKEN}" -lt 32 ]; then
    echo "Set AI_BROWSER_API_TOKEN to a random secret of at least 32 characters." >&2
    echo "Example: export AI_BROWSER_API_TOKEN=\"\$(python3 -c 'import secrets; print(secrets.token_urlsafe(32))')\"" >&2
    exit 1
fi

# Install the application and its runtime dependencies if needed.
if ! python3 -c "import PyQt6, aiohttp" 2>/dev/null; then
    echo "Installing dependencies..."
    python3 -m pip install -e "${SCRIPT_DIR}"
fi

echo "Starting AI-First Browser..."
exec python3 "${SCRIPT_DIR}/main.py"
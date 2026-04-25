#!/usr/bin/env bash
# setup.sh — Create the venv and install all dependencies for RelayHttpVPN App
set -e

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$SCRIPT_DIR"

echo "🛡️  RelayHttpVPN — Setup"
echo "─────────────────────────────"

# Create venv if it doesn't exist
if [ ! -d "venv" ]; then
    echo "→ Creating virtual environment…"
    python3 -m venv venv
fi

echo "→ Installing dependencies…"
venv/bin/pip install --quiet --upgrade pip
venv/bin/pip install --quiet -r requirements.txt
# Also install proxy core deps into same venv
venv/bin/pip install --quiet -r proxy_core/requirements.txt

echo ""
echo "✅  Setup complete!"
echo ""
echo "Launch the app with:"
echo "    venv/bin/python3 app.py"
echo ""
echo "Or just double-click  run.command  in Finder."

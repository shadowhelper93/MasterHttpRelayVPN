#!/usr/bin/env bash
# run.command — Double-click this in Finder to launch RelayHttpVPN
# Make sure setup.sh has been run first.
cd "$(dirname "$0")"
if [ ! -d "venv" ]; then
    echo "Running first-time setup…"
    bash setup.sh
fi
venv/bin/python3 app.py

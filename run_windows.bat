@echo off
title MasterHttpRelayVPN
cd /d "%~dp0"

where python >nul 2>&1
if errorlevel 1 (
    echo Python not found. Please install Python 3.11+ from https://python.org
    pause
    exit /b 1
)

if not exist venv (
    echo Setting up environment...
    python -m venv venv
)

call venv\Scripts\activate.bat

pip show PyQt6 >nul 2>&1
if errorlevel 1 (
    echo Installing dependencies...
    pip install "PyQt6>=6.6.0" "cryptography>=41.0.0" "h2>=4.1.0"
)

python app.py

@echo off
echo VS Code Context Menu Installer
echo ==============================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo Error: Python is not installed or not in PATH
    echo Please install Python from https://python.org
    echo.
    pause
    exit /b 1
)

REM Run the Python script
echo Starting VS Code Context Menu Installer...
python "%~dp0vscode_context_menu_installer.py"

if errorlevel 1 (
    echo.
    echo An error occurred while running the installer.
    pause
)

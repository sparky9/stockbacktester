@echo off
echo Enhanced Stock Analyzer - Windows Installer
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo Python is not installed or not in PATH
    echo Please install Python 3.8 or higher from https://python.org
    pause
    exit /b 1
)

REM Install dependencies
echo Installing dependencies...
pip install -r gui_app\requirements.txt

REM Run the application
echo Starting Enhanced Stock Analyzer...
EnhancedStockAnalyzer_windows.exe

pause

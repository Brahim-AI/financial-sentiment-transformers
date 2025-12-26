@echo off
REM FinSentiment AI Dashboard Launcher
REM Double-click this file to start the dashboard server

echo ========================================
echo   FinSentiment AI Dashboard Launcher
echo ========================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python is not installed or not in PATH
    echo.
    echo Please install Python from https://www.python.org/
    echo.
    pause
    exit /b 1
)

echo [INFO] Python detected
echo [INFO] Starting dashboard server...
echo.

REM Navigate to dashboard directory
cd /d "%~dp0"

REM Start the server
echo [INFO] Server will start on http://localhost:8080
echo [INFO] Press Ctrl+C to stop the server
echo.
echo ========================================
echo.

python server.py

REM If server stops
echo.
echo ========================================
echo [INFO] Server stopped
echo ========================================
pause

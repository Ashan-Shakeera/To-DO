@echo off
echo Starting Todo App...
echo.

REM Check if already running
netstat -ano | findstr :5000 >nul
if not errorlevel 1 (
    echo ⚠️  Todo App is already running!
    echo Opening in browser...
    start http://localhost:5000
    pause
    exit /b 0
)

REM Start the application
cd /d "%~dp0"
python app.py

if errorlevel 1 (
    echo.
    echo ❌ Failed to start Todo App
    echo Please ensure Python is installed
    echo.
    pause
)
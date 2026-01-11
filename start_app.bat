@echo off
echo Starting Todo App...
echo.

REM Check if already running
netstat -ano | findstr :5000 >nul
if %errorlevel% == 0 (
    echo Todo App is already running!
    echo Opening browser...
    start http://localhost:5000
    pause
    exit /b
)

REM Start the app
cd /d "%~dp0"
python app.py

if errorlevel 1 (
    echo Failed to start Todo App
    echo Please check if Python is installed
    pause
)
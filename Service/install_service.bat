@echo off
echo Todo App Service Installation
echo =============================
echo.

REM Check if running as administrator
net session >nul 2>&1
if %errorLevel% neq 0 (
    echo ⚠️  Please run as Administrator!
    echo Right-click and select "Run as administrator"
    pause
    exit /b 1
)

echo Installing Todo App Service...
echo.

REM Install Python packages
pip install pywin32
pip install flask

REM Install service
python TodoAppService.py install

REM Configure service
sc config TodoAppService start= auto
sc description TodoAppService "Todo Application for Office Staff"

echo.
echo Service installed successfully!
echo.
echo To start service: net start TodoAppService
echo To stop service:  net stop TodoAppService
echo.
echo The app will be available at: http://localhost:5000
echo.
pause
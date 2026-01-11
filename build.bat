@echo off
echo Building Todo App Executable...
echo =================================
echo.

REM Check if templates folder exists
if not exist "templates" (
    echo ERROR: templates folder not found!
    echo Creating templates folder...
    mkdir templates
    echo Please add HTML files to templates folder
    pause
    exit /b 1
)

REM Check if required files exist
if not exist "app.py" (
    echo ERROR: app.py not found!
    pause
    exit /b 1
)

if not exist "requirements.txt" (
    echo Creating requirements.txt...
    echo Flask==2.3.3 > requirements.txt
)

echo Step 1: Creating virtual environment...
python -m venv venv_build
call venv_build\Scripts\activate.bat

echo Step 2: Installing dependencies...
pip install -r requirements.txt
pip install pyinstaller

echo Step 3: Building executable...
pyinstaller --onefile --name "TodoApp" --add-data "templates;templates" app.py

echo Step 4: Copying required files to dist folder...
if not exist "dist\templates" mkdir "dist\templates"
xcopy templates dist\templates /E /I /Y
copy todo.db dist\ >nul 2>&1 || echo Note: todo.db will be created on first run
copy start_app.bat dist\ >nul 2>&1
copy start_app.vbs dist\ >nul 2>&1
copy install.bat dist\ >nul 2>&1

echo.
echo ============================================
echo BUILD SUCCESSFUL! ✓
echo.
echo Your executable is in the 'dist' folder:
echo.
echo Files created:
echo   TodoApp.exe      - Main application
echo   templates/       - HTML templates
echo   start_app.bat    - Batch launcher
echo   start_app.vbs    - Desktop launcher
echo   install.bat      - Installation script
echo.
echo To distribute to office staff:
echo   1. Zip the 'dist' folder
echo   2. Send to users
echo   3. Users run install.bat
echo ============================================
echo.
pause
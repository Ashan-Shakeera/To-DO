@echo off
echo Building Todo App Executable...
echo.

REM Create virtual environment
python -m venv venv
call venv\Scripts\activate.bat

REM Install dependencies
pip install -r requirements.txt
pip install pyinstaller
pip install pywin32

REM Create executable
pyinstaller --onefile --windowed --name "TodoApp" --icon=icon.ico --add-data "templates;templates" TodoAppLauncher.py

REM Copy database template
if not exist dist\todo.db copy todo.db dist\

REM Copy templates folder
xcopy templates dist\templates /E /I

echo.
echo ============================================
echo Build Complete!
echo.
echo Files in 'dist' folder:
echo   TodoApp.exe      - Main application
echo   todo.db          - Database file
echo   templates/       - HTML templates
echo.
echo To run: Double-click TodoApp.exe
echo ============================================
pause
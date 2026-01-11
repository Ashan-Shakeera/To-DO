@echo off
echo Todo App Installation
echo =====================
echo.

REM Check Python
python --version >nul 2>&1
if errorlevel 1 (
    echo Python not found!
    echo Please install Python first.
    pause
    exit /b 1
)

echo Installing requirements...
pip install Flask

echo Creating desktop shortcut...

REM Create shortcut using VBS
echo Set WshShell = CreateObject("WScript.Shell") > "%TEMP%\shortcut.vbs"
echo sLinkFile = "%USERPROFILE%\Desktop\Todo App.lnk" >> "%TEMP%\shortcut.vbs"
echo Set oLink = WshShell.CreateShortcut(sLinkFile) >> "%TEMP%\shortcut.vbs"
echo oLink.TargetPath = "%~dp0start_app.vbs" >> "%TEMP%\shortcut.vbs"
echo oLink.WorkingDirectory = "%~dp0" >> "%TEMP%\shortcut.vbs"
echo oLink.Save >> "%TEMP%\shortcut.vbs"
cscript //nologo "%TEMP%\shortcut.vbs"
del "%TEMP%\shortcut.vbs"

echo.
echo ==========================================
echo Installation Complete!
echo.
echo 1. Double-click "Todo App" on Desktop
echo 2. Or run "start_app.bat" in this folder
echo.
echo App will open at: http://localhost:5000
echo ==========================================
pause
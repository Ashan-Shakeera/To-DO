@echo off
echo Todo App Installation
echo =====================
echo.

REM Check Python
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python is not installed!
    echo Please install Python 3.8 or later from:
    echo https://www.python.org/downloads/
    pause
    exit /b 1
)

echo ✅ Python is installed
echo.

REM Create application directory
set APPDIR=%USERPROFILE%\TodoApp
if not exist "%APPDIR%" mkdir "%APPDIR%"
echo 📁 Installing to: %APPDIR%
echo.

REM Copy files
echo 📦 Copying application files...
xcopy . "%APPDIR%" /E /I /Y

REM Create desktop shortcut
echo 📝 Creating desktop shortcut...
echo Set oWS = WScript.CreateObject("WScript.Shell") > "%TEMP%\shortcut.vbs"
echo sLinkFile = "%USERPROFILE%\Desktop\Todo App.lnk" >> "%TEMP%\shortcut.vbs"
echo Set oLink = oWS.CreateShortcut(sLinkFile) >> "%TEMP%\shortcut.vbs"
echo oLink.TargetPath = "%APPDIR%\TodoApp.exe" >> "%TEMP%\shortcut.vbs"
echo oLink.WorkingDirectory = "%APPDIR%" >> "%TEMP%\shortcut.vbs"
echo oLink.Description = "Todo Application" >> "%TEMP%\shortcut.vbs"
echo oLink.Save >> "%TEMP%\shortcut.vbs"
cscript //nologo "%TEMP%\shortcut.vbs"
del "%TEMP%\shortcut.vbs"

REM Create Start Menu shortcut
echo 📝 Creating Start Menu shortcut...
powershell "$s=(New-Object -COM WScript.Shell).CreateShortcut('%APPDATA%\Microsoft\Windows\Start Menu\Programs\Todo App.lnk');$s.TargetPath='%APPDIR%\TodoApp.exe';$s.WorkingDirectory='%APPDIR%';$s.Save()"

echo.
echo ============================================
echo ✅ Installation Complete!
echo.
echo Todo App has been installed successfully.
echo.
echo You can now:
echo 1. Double-click "Todo App" on your Desktop
echo 2. Or find it in Start Menu > Todo App
echo.
echo The app will open in your web browser at:
echo    http://localhost:5000
echo.
echo Press any key to launch the application...
echo ============================================
pause

REM Launch the application
start "" "%APPDIR%\TodoApp.exe"
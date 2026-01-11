import os
import sys
import subprocess
import socket
import time
import webbrowser
import ctypes
import win32api
import win32con
import win32gui
from threading import Thread
from pathlib import Path

class TodoAppLauncher:
    def __init__(self):
        self.app_path = os.path.dirname(os.path.abspath(__file__))
        self.icon_path = os.path.join(self.app_path, "icon.ico")
        self.db_path = os.path.join(self.app_path, "todo.db")
        
    def check_port(self, port=5000):
        """Check if port is available"""
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        try:
            sock.bind(('localhost', port))
            sock.close()
            return True
        except:
            return False
    
    def create_desktop_shortcut(self):
        """Create desktop shortcut"""
        desktop_path = os.path.join(os.path.expanduser('~'), 'Desktop')
        shortcut_path = os.path.join(desktop_path, 'Todo App.lnk')
        
        pythonw_path = sys.executable.replace('python.exe', 'pythonw.exe')
        script_path = os.path.join(self.app_path, 'TodoApp.exe')
        
        if os.path.exists(pythonw_path):
            # Create shortcut using Windows Scripting Host
            import pythoncom
            from win32com.client import Dispatch
            
            shell = Dispatch('WScript.Shell')
            shortcut = shell.CreateShortCut(shortcut_path)
            shortcut.Targetpath = script_path
            shortcut.WorkingDirectory = self.app_path
            shortcut.IconLocation = self.icon_path if os.path.exists(self.icon_path) else ""
            shortcut.save()
            
            print(f"Shortcut created on Desktop: {shortcut_path}")
    
    def create_windows_service(self):
        """Create Windows Service entry"""
        # Create a batch file for easy start
        batch_content = f'''@echo off
echo Starting Todo App...
cd /d "{self.app_path}"
start TodoApp.exe
echo Todo App is running! Open http://localhost:5000 in your browser
pause
'''
        
        batch_path = os.path.join(self.app_path, "Start Todo App.bat")
        with open(batch_path, 'w') as f:
            f.write(batch_content)
        
        print(f"Batch file created: {batch_path}")
    
    def open_browser(self):
        """Open browser after server starts"""
        time.sleep(3)
        webbrowser.open('http://localhost:5000')
    
    def run(self):
        print("=" * 50)
        print("Todo App Launcher")
        print("=" * 50)
        
        # Check if app is already running
        if not self.check_port():
            print("⚠️  Todo App is already running!")
            print("Opening in browser...")
            webbrowser.open('http://localhost:5000')
            input("Press Enter to exit...")
            return
        
        print("Starting Todo App...")
        
        # Create desktop shortcut (first run only)
        if not os.path.exists(os.path.join(os.path.expanduser('~'), 'Desktop', 'Todo App.lnk')):
            self.create_desktop_shortcut()
        
        # Create startup batch file
        self.create_windows_service()
        
        # Start the Flask app
        from app import app
        
        # Open browser in background
        browser_thread = Thread(target=self.open_browser)
        browser_thread.daemon = True
        browser_thread.start()
        
        print("\n✅ Todo App is now running!")
        print("🌐 Open: http://localhost:5000")
        print("📁 Database: todo.db (in app folder)")
        print("\n📌 Press Ctrl+C to stop the application")
        print("=" * 50)
        
        try:
            app.run(host='0.0.0.0', port=5000, debug=False, threaded=True)
        except KeyboardInterrupt:
            print("\n👋 Todo App stopped.")
        except Exception as e:
            print(f"\n❌ Error: {e}")
            input("Press Enter to exit...")

if __name__ == '__main__':
    launcher = TodoAppLauncher()
    launcher.run()
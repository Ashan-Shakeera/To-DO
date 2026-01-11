import sys
import os
import threading
import webbrowser
from app import app

def open_browser():
    """Open browser when app starts"""
    import time
    time.sleep(2)  # Wait for server to start
    webbrowser.open('http://localhost:5000')

if __name__ == '__main__':
    # Start browser in separate thread
    browser_thread = threading.Thread(target=open_browser)
    browser_thread.daemon = True
    browser_thread.start()
    
    # Run the Flask app
    app.run(debug=False, host='0.0.0.0', port=5000)
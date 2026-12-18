@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
    py -3 -m venv .venv
    if errorlevel 1 python -m venv .venv
)
if not exist ".venv\Scripts\python.exe" (
    echo Python 3.10 or newer is required. Install Python and try again.
    pause
    exit /b 1
)
".venv\Scripts\python.exe" -c "import sys; assert sys.version_info[:2].__ge__((3, 10))" >nul 2>&1
if errorlevel 1 (
    echo Python 3.10 or newer is required. Recreate .venv with a newer Python.
    pause
    exit /b 1
)
".venv\Scripts\python.exe" -c "import flask; from importlib.metadata import version; assert version('Flask') == '3.1.2'" >nul 2>&1
if errorlevel 1 (
    echo Installing project dependencies for the first run...
    ".venv\Scripts\python.exe" -m pip install -r requirements.txt
    if errorlevel 1 (
        echo Dependency installation failed. Check your internet connection.
        pause
        exit /b 1
    )
)
echo Open http://127.0.0.1:5000/ in your browser. Press Ctrl+C to stop.
".venv\Scripts\python.exe" app.py
pause

@echo off
setlocal
cd /d "%~dp0"

if not exist ".venv\Scripts\python.exe" (
    echo [1/3] Creating virtual environment...
    python -m venv .venv
    if errorlevel 1 (
        echo [ERROR] python not found. Install Python and add it to PATH.
        pause
        exit /b 1
    )
    echo [2/3] Installing dependencies...
    ".venv\Scripts\python.exe" -m pip install -r requirements.txt
) else (
    echo [1/3] Using existing virtual environment.
)

if not exist "app.db" (
    echo [3/3] Seeding demo data...
    ".venv\Scripts\python.exe" seed.py
)

echo.
echo Server starting: http://127.0.0.1:8000/docs
echo Press Ctrl+C to stop.
".venv\Scripts\python.exe" -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload

if errorlevel 1 (
    echo.
    echo [ERROR] Server exited with an error.
    pause
)

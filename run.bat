@echo off
REM ============================================================
REM run.bat — NexShop quick-start script (Windows)
REM Usage: double-click or run from cmd
REM ============================================================

echo.
echo   ⬡  NexShop - Quick Start
echo   ─────────────────────────────────

REM 1. Virtual environment
IF NOT EXIST venv (
    echo   Creating virtual environment...
    python -m venv venv
)
call venv\Scripts\activate.bat
echo   Virtual environment active

REM 2. Dependencies
echo   Installing dependencies...
pip install -q -r requirements.txt
echo   Dependencies installed

REM 3. .env check
IF NOT EXIST .env (
    copy .env.example .env
    echo.
    echo   WARNING: .env created from template.
    echo   Edit it with your MySQL credentials then re-run this script.
    echo.
    pause
    exit /b
)

REM 4. Database init
echo   Initialising database...
python init_db.py

REM 5. Launch
echo.
echo   Starting NexShop on http://localhost:5000
echo   ─────────────────────────────────
python app.py
pause

@echo off
title Briefly - Text Summarizer
cd /d "%~dp0"
if not exist "app.py" if exist "ai-text-summarizer\app.py" cd /d "ai-text-summarizer"
if not exist "app.py" (
    echo [Briefly] Could not find app.py next to this launcher.
    pause
    exit /b 1
)
set "PY=python"
where python >nul 2>nul
if errorlevel 1 set "PY=py"
echo Installing requirements...
%PY% -m pip install -r requirements.txt
echo.
echo Starting Briefly at http://127.0.0.1:5002
start "" http://127.0.0.1:5002
%PY% app.py
pause

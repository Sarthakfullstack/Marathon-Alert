@echo off
title Marathon Alert Launcher
cd /d "%~dp0"

REM Try pythonw first (no console window)
where pythonw >nul 2>&1
if %ERRORLEVEL% EQU 0 (
    start "" pythonw main.py
    exit /b
)

REM Fallback to python
where python >nul 2>&1
if %ERRORLEVEL% EQU 0 (
    python main.py
    exit /b
)

echo [ERROR] Python was not found on your system PATH!
echo Please make sure Python is installed and added to PATH.
pause

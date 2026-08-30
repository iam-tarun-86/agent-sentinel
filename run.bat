@echo off
setlocal enabledelayedexpansion
title AGENT-SENTINEL Launcher & Process Supervisor

cd /d "%~dp0"

echo ===============================================================================
echo   Starting AGENT-SENTINEL Automatic Lifecycle Manager...
echo ===============================================================================

:: Run the Python supervisor engine which handles automatic health checks and signals
python run_sentinel.py

:: Backup fallback cleanup on batch exit
:SHUTDOWN_CLEANUP
echo.
echo [*] Performing secondary batch port verification...
for /f "tokens=5" %%a in ('netstat -ano ^| findstr :8000 ^| findstr LISTENING') do (
    taskkill /F /PID %%a > nul 2>&1
)
for /f "tokens=5" %%a in ('netstat -ano ^| findstr :5173 ^| findstr LISTENING') do (
    taskkill /F /PID %%a > nul 2>&1
)
echo [OK] All ports freed. Exiting cleanly.
exit /b 0

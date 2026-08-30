@echo off
setlocal enabledelayedexpansion
title AGENT-SENTINEL Service Manager

:MENU
cls
echo ===============================================================================
echo                AGENT-SENTINEL: Service Control ^& Health Manager
echo                Author: Tarun R (B.E. CSE AI ^& ML - SKCT)
echo ===============================================================================
echo.
echo   [1] Health Check ^& Port Inspection (Ports 8000 ^& 5173)
echo   [2] Start All Servers (FastAPI Backend + Vite Frontend)
echo   [3] Stop All Servers (Clean Shutdown of Ports 8000 ^& 5173)
echo   [4] Run Core Subsystem Test Suite
echo   [5] Exit
echo.
echo ===============================================================================
set /p choice="Enter your choice (1-5): "

if "%choice%"=="1" goto HEALTH_CHECK
if "%choice%"=="2" goto START_SERVERS
if "%choice%"=="3" goto STOP_SERVERS
if "%choice%"=="4" goto RUN_TESTS
if "%choice%"=="5" goto EXIT_SCRIPT

echo [ERROR] Invalid choice. Please select 1-5.
pause
goto MENU

:HEALTH_CHECK
cls
echo ===============================================================================
echo   [+] Inspecting AGENT-SENTINEL Ports and Subsystems...
echo ===============================================================================
echo.

echo [*] Checking Backend Port (8000)...
netstat -ano | findstr :8000 > nul
if %errorlevel% equ 0 (
    echo   [ONLINE] Port 8000 is ACTIVE.
    for /f "tokens=5" %%a in ('netstat -ano ^| findstr :8000 ^| findstr LISTENING') do (
        echo   [PID] Backend Process ID: %%a
    )
    echo [*] Probing FastAPI /health endpoint...
    powershell -Command "try { $res = Invoke-RestMethod -Uri 'http://localhost:8000/health' -TimeoutSec 3; Write-Host '  [STATUS] Health Endpoint OK: Autoencoder Threshold tau =' $res.anomaly_threshold -ForegroundColor Green } catch { Write-Host '  [WARNING] Port open but HTTP health check timed out.' -ForegroundColor Yellow }"
) else (
    echo   [OFFLINE] Port 8000 is NOT listening. Backend server is stopped.
)

echo.
echo [*] Checking Frontend Port (5173)...
netstat -ano | findstr :5173 > nul
if %errorlevel% equ 0 (
    echo   [ONLINE] Port 5173 is ACTIVE.
    for /f "tokens=5" %%a in ('netstat -ano ^| findstr :5173 ^| findstr LISTENING') do (
        echo   [PID] Frontend Process ID: %%a
    )
) else (
    echo   [OFFLINE] Port 5173 is NOT listening. Vite dev server is stopped.
)

echo.
echo ===============================================================================
pause
goto MENU

:START_SERVERS
cls
echo ===============================================================================
echo   [+] Starting AGENT-SENTINEL Infrastructure...
echo ===============================================================================
echo.

echo [*] Starting FastAPI Backend on http://localhost:8000...
start "AGENT-SENTINEL Backend (Port 8000)" cmd /k "cd /d %~dp0 && python -m backend.app"
timeout /t 2 /nobreak > nul

echo [*] Starting Vite React Frontend on http://localhost:5173...
start "AGENT-SENTINEL Frontend (Port 5173)" cmd /k "cd /d %~dp0frontend && npm run dev"
timeout /t 2 /nobreak > nul

echo.
echo [SUCCESS] Both servers launched in dedicated background windows!
echo   - Backend:  http://localhost:8000/docs
echo   - Frontend: http://localhost:5173/
echo.
pause
goto MENU

:STOP_SERVERS
cls
echo ===============================================================================
echo   [-] Performing Clean Shutdown of AGENT-SENTINEL Servers...
echo ===============================================================================
echo.

echo [*] Scanning for processes listening on Port 8000 (Backend)...
for /f "tokens=5" %%a in ('netstat -ano ^| findstr :8000 ^| findstr LISTENING') do (
    echo   [KILL] Terminating Backend PID: %%a
    taskkill /F /PID %%a > nul 2>&1
)

echo [*] Scanning for processes listening on Port 5173 (Frontend)...
for /f "tokens=5" %%a in ('netstat -ano ^| findstr :5173 ^| findstr LISTENING') do (
    echo   [KILL] Terminating Frontend PID: %%a
    taskkill /F /PID %%a > nul 2>&1
)

timeout /t 1 /nobreak > nul
echo.
echo [*] Verifying all ports are clear...
netstat -ano | findstr :8000 > nul
if %errorlevel% neq 0 (
    echo   [OK] Port 8000 is clean and closed.
) else (
    echo   [WARN] Port 8000 still in use.
)

netstat -ano | findstr :5173 > nul
if %errorlevel% neq 0 (
    echo   [OK] Port 5173 is clean and closed.
) else (
    echo   [WARN] Port 5173 still in use.
)

echo.
echo [SUCCESS] All AGENT-SENTINEL services successfully terminated.
echo.
pause
goto MENU

:RUN_TESTS
cls
echo ===============================================================================
echo   [+] Executing AGENT-SENTINEL Subsystem Test Suite...
echo ===============================================================================
echo.
python "%~dp0backend\tests\run_tests.py"
echo.
pause
goto MENU

:EXIT_SCRIPT
echo.
echo Exiting AGENT-SENTINEL Service Manager. Goodbye!
timeout /t 1 > nul
exit /b 0

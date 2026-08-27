@echo off
setlocal enabledelayedexpansion

REM ==============================================================================
REM ATLAS AI Employee Operating System — Graceful Service Shutdown Script
REM Version 1.0.0
REM ==============================================================================

set "ROOT_DIR=%~dp0"
cd /d "%ROOT_DIR%"

echo ========================================
echo  Stopping ATLAS AI Employee OS Services
echo ========================================
echo.

REM Stop Docker compose if active
docker --version >nul 2>&1
if %ERRORLEVEL% EQU 0 (
    if exist "docker-compose.prod.yml" (
        echo Stopping Docker containers...
        docker compose -f docker-compose.prod.yml down >nul 2>&1
    )
)

REM Terminate backend process listening on port 8000
for /f "tokens=5" %%a in ('netstat -aon ^| findstr ":8000" ^| findstr "LISTENING"') do (
    echo Stopping backend process (PID %%a)...
    taskkill /f /pid %%a >nul 2>&1
)

REM Terminate frontend process listening on port 5173
for /f "tokens=5" %%a in ('netstat -aon ^| findstr ":5173" ^| findstr "LISTENING"') do (
    echo Stopping frontend process (PID %%a)...
    taskkill /f /pid %%a >nul 2>&1
)

REM Also close any titled cmd windows if open
taskkill /fi "WINDOWTITLE eq ATLAS Backend (Port 8000)*" /f >nul 2>&1
taskkill /fi "WINDOWTITLE eq ATLAS Frontend (Port 5173)*" /f >nul 2>&1

echo.
echo [OK] All ATLAS services stopped successfully.
echo.
timeout /t 2 >nul

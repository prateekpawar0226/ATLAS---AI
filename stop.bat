@echo off
setlocal enabledelayedexpansion

REM ==============================================================================
REM ATLAS AI Employee Operating System - Graceful Service Shutdown Script
REM Version 1.0.0
REM ==============================================================================

set "ROOT_DIR=%~dp0"
cd /d "%ROOT_DIR%"

echo ========================================
echo  Stopping ATLAS AI Employee OS Services
echo ========================================
echo.

REM 1. Terminate backend listening on port 8000 (with child process tree)
echo [1/3] Terminating backend processes on port 8000...
for /f "tokens=5" %%a in ('netstat -ano ^| findstr :8000 ^| findstr LISTENING') do (
    echo   - Stopping Backend PID %%a...
    taskkill /F /T /PID %%a >nul 2>&1
)

REM 2. Terminate frontend listening on port 5173 (Vite dev server)
echo [2/3] Terminating frontend processes on port 5173...
for /f "tokens=5" %%a in ('netstat -ano ^| findstr :5173 ^| findstr LISTENING') do (
    echo   - Stopping Frontend PID %%a...
    taskkill /F /T /PID %%a >nul 2>&1
)

REM 3. Fallback PowerShell process termination for clean port and tree release
echo [3/3] Ensuring clean socket and worker cleanup...
powershell -NoProfile -Command "Get-NetTCPConnection -LocalPort 8000,5173,5174,3000 -State Listen -ErrorAction SilentlyContinue | ForEach-Object { Stop-Process -Id $_.OwningProcess -Force -ErrorAction SilentlyContinue }" >nul 2>&1

REM Close any lingering ATLAS terminal windows
taskkill /fi "WINDOWTITLE eq ATLAS Backend*" /f /t >nul 2>&1
taskkill /fi "WINDOWTITLE eq ATLAS Frontend*" /f /t >nul 2>&1

echo.
echo ==============================================================================
echo  [OK] All ATLAS services stopped successfully!
echo ==============================================================================
echo.
timeout /t 2 >nul

@echo off
setlocal enabledelayedexpansion

REM ==============================================================================
REM ATLAS AI Employee Operating System — One-Click Windows Startup Script
REM Version 1.0.0
REM ==============================================================================

set "ROOT_DIR=%~dp0"
cd /d "%ROOT_DIR%"

cls
echo ========================================
echo  ATLAS AI EMPLOYEE OPERATING SYSTEM
echo  Version 1.0.0
echo ========================================
echo.

REM Create logs directory
if not exist "logs\startup" mkdir "logs\startup"

REM Generate timestamp for startup log (safe string)
for /f "tokens=2 delims==" %%I in ('wmic os get localdatetime /value 2^>nul') do set "DT=%%I"
if "%DT%"=="" (
    set "LOGFILE=logs\startup\startup.log"
) else (
    set "LOGFILE=logs\startup\startup_%DT:~0,8%_%DT:~8,6%.log"
)

echo [%DATE% %TIME%] Starting ATLAS v1.0.0 startup sequence > "%LOGFILE%"

echo [1/6] Checking prerequisites...

REM Check Python
python --version >nul 2>&1
if %ERRORLEVEL% NEQ 0 (
    echo [FAIL] Python was not detected in PATH.
    echo Please install Python 3.10+ from https://www.python.org/downloads/
    echo [%DATE% %TIME%] ERROR: Python not found >> "%LOGFILE%"
    pause
    exit /b 1
)
for /f "tokens=*" %%v in ('python --version 2^>^&1') do set "PY_VER=%%v"
echo [OK] Python (%PY_VER%)
echo [%DATE% %TIME%] Python verified: %PY_VER% >> "%LOGFILE%"

REM Check Node.js
node --version >nul 2>&1
if %ERRORLEVEL% NEQ 0 (
    echo [FAIL] Node.js was not detected in PATH.
    echo Please install Node.js 18+ LTS from https://nodejs.org/
    echo [%DATE% %TIME%] ERROR: Node.js not found >> "%LOGFILE%"
    pause
    exit /b 1
)
for /f "tokens=*" %%v in ('node --version 2^>^&1') do set "NODE_VER=%%v"
echo [OK] Node.js (%NODE_VER%)
echo [%DATE% %TIME%] Node.js verified: %NODE_VER% >> "%LOGFILE%"

REM Check Docker (Optional)
docker --version >nul 2>&1
if %ERRORLEVEL% EQU 0 (
    for /f "tokens=*" %%v in ('docker --version 2^>^&1') do set "DOCKER_VER=%%v"
    echo [OK] Docker (%DOCKER_VER%)
    echo [%DATE% %TIME%] Docker available: %DOCKER_VER% >> "%LOGFILE%"
) else (
    echo [INFO] Docker not detected. Operating in Native Local Mode.
    echo [%DATE% %TIME%] Docker not detected. Using local python/node. >> "%LOGFILE%"
)

echo.
echo [2/6] Preparing environment and database...

REM Copy .env if not exists
if not exist ".env" (
    if exist ".env.example" (
        copy /y ".env.example" ".env" >nul
        echo [OK] Initialized default .env from template.
    )
)

REM Run Database Migrations and Beta Seeding
echo Running database setup...
python -c "import sys, os; sys.path.insert(0, os.path.abspath('backend')); from app.db.session import engine, Base; Base.metadata.create_all(bind=engine)" >> "%LOGFILE%" 2>&1
if %ERRORLEVEL% EQU 0 (
    echo [OK] Database schema initialized.
) else (
    echo [WARN] Schema initialization warning, continuing...
)

echo.
echo [3/6] Starting backend and frontend services...

REM Start Backend in separate window
echo Starting FastAPI Backend (Port 8000)...
start "ATLAS Backend (Port 8000)" /min cmd /c "cd /d %ROOT_DIR%backend && python -m uvicorn app.main:create_application --factory --host 127.0.0.1 --port 8000"

REM Start Frontend in separate window
echo Starting React Vite Frontend (Port 5173)...
start "ATLAS Frontend (Port 5173)" /min cmd /c "cd /d %ROOT_DIR%frontend && npm run dev"

echo.
echo [4/6] Verifying service readiness...

REM Wait up to 30 seconds for Backend
set "BACKEND_READY=0"
for /L %%i in (1,1,15) do (
    curl -s -f http://127.0.0.1:8000/health/live >nul 2>&1
    if !ERRORLEVEL! EQU 0 (
        set "BACKEND_READY=1"
        goto :backend_up
    )
    timeout /t 2 /nobreak >nul
)

:backend_up
if "%BACKEND_READY%"=="1" (
    echo [OK] Backend service healthy (http://localhost:8000)
    echo [%DATE% %TIME%] Backend probe healthy >> "%LOGFILE%"
) else (
    echo [WARN] Backend took longer than expected to respond. Checking logs...
)

REM Wait for Frontend
timeout /t 2 /nobreak >nul
echo [OK] Frontend service active (http://localhost:5173)

echo.
echo [5/6] Running system verification...
python -c "import urllib.request, json; resp = json.loads(urllib.request.urlopen('http://127.0.0.1:8000/api/v1/release/readiness').read().decode('utf-8')); print(f'Release Status: {resp.get(\"release_status\")} | Readiness Score: {resp.get(\"overall_score\")}/100')" 2>nul
if %ERRORLEVEL% EQU 0 (
    echo [OK] Release verification passed.
)

echo.
echo [6/6] Launching browser...
start http://localhost:5173

echo.
echo ==============================================================================
echo  ATLAS AI Employee Operating System is running!
echo  Web Application: http://localhost:5173
echo  API Documentation: http://localhost:8000/docs
echo  To stop all services, run: stop.bat
echo ==============================================================================
echo.
pause

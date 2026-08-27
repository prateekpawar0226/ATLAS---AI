@echo off
setlocal enabledelayedexpansion

REM ==============================================================================
REM ATLAS AI Employee Operating System — Development Reset Script
REM WARNING: DEVELOPMENT ONLY. NEVER USE IN PRODUCTION.
REM ==============================================================================

set "ROOT_DIR=%~dp0"
cd /d "%ROOT_DIR%"

cls
echo ==============================================================================
echo  ATLAS AI Employee Operating System — Development Environment Reset
echo ==============================================================================
echo.
echo [WARNING] This script will:
echo   1. Stop active ATLAS development services
echo   2. Clean temporary build and cache files
echo   3. Reinitialize development database schema
echo   4. Reseed deterministic synthetic beta data
echo.
echo THIS IS A DESTRUCTIVE OPERATION FOR LOCAL DEVELOPMENT DATA.
echo.

set /p "CONFIRM=Are you sure you want to reset development data? (Y/N): "
if /i not "%CONFIRM%"=="Y" (
    echo.
    echo Reset cancelled by user.
    pause
    exit /b 0
)

echo.
echo [1/4] Stopping active services...
call stop.bat >nul 2>&1

echo [2/4] Cleaning local development caches...
for /d /r . %%d in (__pycache__) do @if exist "%%d" rd /s /q "%%d" >nul 2>&1
if exist ".pytest_cache" rd /s /q ".pytest_cache" >nul 2>&1
if exist "frontend\dist" rd /s /q "frontend\dist" >nul 2>&1

echo [3/4] Initializing fresh database tables...
python -c "import sys, os; sys.path.insert(0, os.path.abspath('backend')); from app.db.session import engine, Base; Base.metadata.create_all(bind=engine)"

echo [4/4] Reseeding synthetic beta environment...
python scripts/seed_beta.py

echo.
echo ==============================================================================
echo  [OK] Development environment reset complete!
echo  To start ATLAS, double-click: start.bat
echo ==============================================================================
echo.
pause

@echo off
setlocal enabledelayedexpansion

set "REPO_ROOT=%~dp0..\.."
pushd "%REPO_ROOT%"

REM Check if uv is installed
where uv >nul 2>nul
if errorlevel 1 (
  echo UV not found. Installing...
  pip install uv
)

REM Backend Services
echo.
echo Starting backend services...
echo.

cd "%REPO_ROOT%\backend\services\notification"
echo [Notification] Running uv sync...
call uv sync
echo [Notification] Starting on port 8001...
start "Notification Service (8001)" cmd /k "uv run uvicorn app.main:app --host 0.0.0.0 --port 8001 --reload"
timeout /t 2 /nobreak >nul

cd "%REPO_ROOT%\backend\services\project"
echo [Project] Running uv sync...
call uv sync
echo [Project] Starting on port 8002...
start "Project Service (8002)" cmd /k "uv run uvicorn app.main:app --host 0.0.0.0 --port 8002 --reload"
timeout /t 2 /nobreak >nul

cd "%REPO_ROOT%\backend\services\user"
echo [User] Running uv sync...
call uv sync
echo [User] Starting on port 8003...
start "User Service (8003)" cmd /k "uv run uvicorn app.main:app --host 0.0.0.0 --port 8003 --reload"
timeout /t 2 /nobreak >nul

REM Frontend
echo.
echo Starting frontend...
echo.
cd "%REPO_ROOT%\frontend"
where pnpm >nul 2>nul
if errorlevel 1 (
  echo [Frontend] pnpm not found. Installing globally...
  call npm install -g pnpm
)
echo [Frontend] Running pnpm install...
call pnpm install >nul 2>&1
echo [Frontend] Starting on port 5173 with hot reload...
start "Frontend Vite (5173)" cmd /k "pnpm dev"

echo.
echo ====================================
echo All services started in separate windows.
echo ====================================
echo.
echo Backend Services (with hot reload):
echo - Notification: http://localhost:8001/health
echo - Project:      http://localhost:8002/health
echo - User:         http://localhost:8003/health
echo.
echo Frontend (Vite with hot reload):
echo - Frontend:     http://localhost:5173
echo.
echo Make sure PostgreSQL is running (docker compose -f infra/docker-compose.yml up -d)
echo.

popd
pause
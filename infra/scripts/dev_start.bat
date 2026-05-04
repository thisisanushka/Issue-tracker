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

REM Ensure PostgreSQL is up before backend services start
where docker >nul 2>nul
if errorlevel 1 (
  echo Docker CLI not found. Start Docker Desktop and install docker CLI.
  popd
  exit /b 1
)

echo.
echo Starting PostgreSQL container...
docker compose -f "%REPO_ROOT%\infra\docker-compose.yml" up -d postgres_db >nul

set "DB_READY=0"
for /l %%I in (1,1,30) do (
  docker exec postgres_db pg_isready -U postgres -d postgres >nul 2>nul
  if !errorlevel! equ 0 (
    set "DB_READY=1"
    goto :db_ready
  )
  timeout /t 1 /nobreak >nul
)

:db_ready
if "%DB_READY%"=="0" (
  echo PostgreSQL did not become ready in time.
  popd
  exit /b 1
)

echo PostgreSQL is ready.
for %%D in (user_db project_db notification_db) do (
  docker exec postgres_db psql -U postgres -d postgres -tAc "SELECT 1 FROM pg_database WHERE datname='%%D'" | findstr /R "^1$" >nul
  if errorlevel 1 (
    echo Creating database %%D...
    docker exec postgres_db psql -U postgres -d postgres -c "CREATE DATABASE %%D;" >nul
  )
)

echo Cleaning up stale listeners on dev ports...
for %%P in (8001 8002 8003 5173) do (
  powershell -NoProfile -Command "Get-NetTCPConnection -LocalPort %%P -State Listen -ErrorAction SilentlyContinue | Select-Object -ExpandProperty OwningProcess -Unique | ForEach-Object { Stop-Process -Id $_ -Force -ErrorAction SilentlyContinue }" >nul 2>nul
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

cd "%REPO_ROOT%\backend\services\search"
echo [Search] Running uv sync...
call uv sync
echo [Search] Starting on port 8004...
start "Search Service (8004)" cmd /k "uv run uvicorn app.main:app --host 0.0.0.0 --port 8004 --reload"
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
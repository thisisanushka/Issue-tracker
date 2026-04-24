@echo off
setlocal
 
set "REPO_ROOT=%~dp0..\.."
pushd "%REPO_ROOT%"

where py >nul 2>nul
if errorlevel 1 (
  echo Python launcher "py" not found. Install Python 3.12+ and retry.
  popd
  exit /b 1
)

echo Installing/updating tooling...
pip install --upgrade pip
if errorlevel 1 (
  echo Failed to upgrade pip.
  popd
  exit /b 1
)

pip install ruff pre-commit
if errorlevel 1 (
  echo Failed to install ruff/pre-commit.
  popd
  exit /b 1
)

echo Installing git pre-commit hook...
pre-commit install
if errorlevel 1 (
  echo Failed to install pre-commit hook.
  popd
  exit /b 1
)

echo linters and hooks setup complete.
echo ruff runs on the commits directly. 
echo precommit is configured for the biome + ruff.

popd
echo Dev setup complete.
exit /b 0
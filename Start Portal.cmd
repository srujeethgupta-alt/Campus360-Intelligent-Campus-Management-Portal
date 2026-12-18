@echo off
setlocal
cd /d "%~dp0"
set "PYTHON=python"
if exist ".portal-venv\Scripts\python.exe" set "PYTHON=.portal-venv\Scripts\python.exe"
"%PYTHON%" backend\app.py --open %*
if errorlevel 1 (
  echo Check README.md for setup instructions. If the portal is already running, open http://127.0.0.1:5000/
  pause
)

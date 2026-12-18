@echo off
setlocal
cd /d "%~dp0"
echo This closes the local Campus360 server and its demo. Unsaved work and temporary demo changes will be lost.
choice /C YN /M "Close the portal servers"
if errorlevel 2 exit /b
powershell.exe -NoProfile -Command "$python = Join-Path (Get-Location) '.portal-venv\Scripts\python.exe'; $prefix = [char]34 + $python + [char]34 + ' backend/app.py'; $allowed = @($prefix, ($prefix + ' --demo --port 5050')); Get-CimInstance Win32_Process -Filter 'Name = ''python.exe''' | Where-Object { $_.CommandLine -in $allowed } | ForEach-Object { Stop-Process -Id $_.ProcessId }"
echo If you started the portal in a visible terminal, press Ctrl+C in that terminal.
pause

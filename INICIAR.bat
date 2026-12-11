@echo off
setlocal
cd /d "%~dp0"
where py >nul 2>nul || (echo Instala Python 3.11 o superior desde https://www.python.org/downloads/ y marca Add Python to PATH.& pause& exit /b 1)
if not exist .venv\Scripts\python.exe py -3 -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
if errorlevel 1 (pause& exit /b 1)
start "Costa Brava" cmd /c "timeout /t 3 /nobreak >nul & start http://127.0.0.1:8000"
.venv\Scripts\python.exe app.py
pause

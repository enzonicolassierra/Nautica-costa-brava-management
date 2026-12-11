@echo off
setlocal
cd /d "%~dp0"
echo ================================================
echo  COSTA BRAVA MANAGEMENT - COMPILAR INSTALADOR
echo ================================================
where py >nul 2>nul || (echo Instala Python 3.11+ y marca Add to PATH.& pause& exit /b 1)
if not exist .venv\Scripts\python.exe py -3 -m venv .venv
.venv\Scripts\python.exe -m pip install --upgrade pip
.venv\Scripts\python.exe -m pip install -r requirements.txt
if errorlevel 1 goto error
.venv\Scripts\python.exe -m PyInstaller --noconfirm --clean --windowed --onedir --name CostaBravaManagement --add-data "static;static" --collect-all webview --hidden-import=webview.platforms.edgechromium desktop.py
if errorlevel 1 goto error
where ISCC >nul 2>nul || (echo No se encontro Inno Setup. Instala Inno Setup 6 desde https://jrsoftware.org/isinfo.php y vuelve a ejecutar este archivo.& pause& exit /b 1)
ISCC installer.iss
if errorlevel 1 goto error
echo.
echo Instalador generado en dist\installer\CostaBravaManagement_Setup.exe
echo.
pause
exit /b 0
:error
echo.
echo Hubo un error al compilar. Revisa los mensajes anteriores.
pause
exit /b 1

@echo off
setlocal
set "DB=%APPDATA%\CostaBravaManagement\costa_brava.db"
if not exist "%DB%" set "DB=%USERPROFILE%\.costa_brava_management\costa_brava.db"
if not exist "%DB%" (echo No se encontro la base de datos local.& pause& exit /b 1)
set "DEST=%USERPROFILE%\Desktop\Respaldo_Costa_Brava_%DATE:/=-%.db"
copy "%DB%" "%DEST%" >nul
if errorlevel 1 (echo No se pudo crear el respaldo.& pause& exit /b 1)
echo Respaldo creado: %DEST%
pause

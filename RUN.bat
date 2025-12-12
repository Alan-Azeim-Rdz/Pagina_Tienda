@echo off
REM Script para iniciar la aplicacion Steam OG
cls
echo =====================================================
echo   STEAM OG - Iniciando Aplicacion
echo =====================================================
echo.

cd /d "%~dp0"

REM Verificar que el venv existe
if not exist "venv\Scripts\python.exe" (
    echo ERROR: Virtual environment no encontrado
    echo Ejecuta: python -m venv venv
    pause
    exit /b 1
)

REM Activar venv e iniciar app
echo [*] Iniciando Flask...
echo.

"%~dp0venv\Scripts\python.exe" app.py

pause

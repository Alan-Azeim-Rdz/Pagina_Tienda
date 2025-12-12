@echo off
REM Script para iniciar SQL Server Express
REM Debes ejecutar como Administrador

echo ========================================
echo Iniciando SQL Server SQLEXPRESS...
echo ========================================

REM Iniciar el servicio
net start MSSQL$SQLEXPRESS

if %ERRORLEVEL% EQU 0 (
    echo.
    echo [OK] SQL Server iniciado exitosamente
    echo.
    echo Ahora puedes correr tu aplicacion Flask:
    echo   python app.py
) else (
    echo.
    echo [ERROR] No se pudo iniciar SQL Server
    echo Posibles problemas:
    echo   1. No tienes permisos de Administrador
    echo   2. El servicio no existe
    echo   3. SQL Server Express no está instalado
    echo.
    echo Para verificar servicios disponibles:
    echo   sc query | findstr MSSQL
)

pause

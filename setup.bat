@echo off
REM Script de configuración rápida para Steam OG - Windows PowerShell

echo.
echo ================================================
echo       Steam OG - Configuración Inicial
echo ================================================
echo.

REM Crear entorno virtual
echo [1/4] Creando entorno virtual...
python -m venv venv
if %ERRORLEVEL% neq 0 (
    echo Error creando entorno virtual
    pause
    exit /b 1
)

REM Activar entorno virtual
echo [2/4] Activando entorno virtual...
call venv\Scripts\activate.bat
if %ERRORLEVEL% neq 0 (
    echo Error activando entorno virtual
    pause
    exit /b 1
)

REM Instalar dependencias
echo [3/4] Instalando dependencias...
pip install --upgrade pip
pip install -r requirements.txt
if %ERRORLEVEL% neq 0 (
    echo Error instalando dependencias
    pause
    exit /b 1
)

REM Ejecutar verificación
echo [4/4] Verificando estructura...
python check_structure.py

echo.
echo ================================================
echo       Configuración completada!
echo ================================================
echo.
echo Proximos pasos:
echo   1. Edita el archivo .env con tus datos
echo   2. Asegurate que SQL Server este corriendo
echo   3. Ejecuta: python app.py
echo.
pause

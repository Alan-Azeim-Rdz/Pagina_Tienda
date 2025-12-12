#!/usr/bin/env pwsh
# Script de configuración rápida para Steam OG - Windows PowerShell

Write-Host ""
Write-Host "================================================" -ForegroundColor Cyan
Write-Host "       Steam OG - Configuración Inicial" -ForegroundColor Cyan
Write-Host "================================================" -ForegroundColor Cyan
Write-Host ""

# Crear entorno virtual
Write-Host "[1/4] Creando entorno virtual..." -ForegroundColor Yellow
python -m venv venv
if ($LASTEXITCODE -ne 0) {
    Write-Host "Error creando entorno virtual" -ForegroundColor Red
    exit 1
}

# Activar entorno virtual
Write-Host "[2/4] Activando entorno virtual..." -ForegroundColor Yellow
& ".\venv\Scripts\Activate.ps1"
if ($LASTEXITCODE -ne 0) {
    Write-Host "Error activando entorno virtual" -ForegroundColor Red
    exit 1
}

# Instalar dependencias
Write-Host "[3/4] Instalando dependencias..." -ForegroundColor Yellow
python -m pip install --upgrade pip
pip install -r requirements.txt
if ($LASTEXITCODE -ne 0) {
    Write-Host "Error instalando dependencias" -ForegroundColor Red
    exit 1
}

# Ejecutar verificación
Write-Host "[4/4] Verificando estructura..." -ForegroundColor Yellow
python check_structure.py

Write-Host ""
Write-Host "================================================" -ForegroundColor Green
Write-Host "       Configuración completada!" -ForegroundColor Green
Write-Host "================================================" -ForegroundColor Green
Write-Host ""
Write-Host "Proximos pasos:" -ForegroundColor Yellow
Write-Host "  1. Edita el archivo .env con tus datos"
Write-Host "  2. Asegurate que SQL Server este corriendo"
Write-Host "  3. Ejecuta: python app.py"
Write-Host ""

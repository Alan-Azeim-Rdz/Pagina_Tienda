#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Script para diagnosticar problemas de conexion a SQL Server
"""
import sys
import os

print("=" * 60)
print("DIAGNOSTICO DE CONEXION A SQL SERVER")
print("=" * 60)

# 1. Verificar si pyodbc está instalado
print("\n[1] Verificando pyodbc...")
try:
    import pyodbc
    print(f"[OK] pyodbc versión: {pyodbc.version}")
except ImportError as e:
    print(f"[ERROR] pyodbc no está instalado: {e}")
    sys.exit(1)

# 2. Listar drivers ODBC disponibles
print("\n[2] Drivers ODBC disponibles:")
drivers = pyodbc.drivers()
for driver in drivers:
    print(f"  - {driver}")

if not any("SQL Server" in d for d in drivers):
    print("  [ADVERTENCIA] No se encontró 'ODBC Driver 17 for SQL Server'")
    print("  Instálalo desde: https://learn.microsoft.com/en-us/sql/connect/odbc/download-odbc-driver-for-sql-server")

# 3. Verificar la cadena de conexión
print("\n[3] Configuracion de conexion:")
server = "LUX_ALAN\\SQLEXPRESS"
database = "STEAM_OG"
print(f"  Server: {server}")
print(f"  Database: {database}")
print(f"  Connection: Trusted Connection (Windows Auth)")

# 4. Intentar conexiones
print("\n[4] Intentando conexiones...")

# Intento 1: Usando el nombre completo con barras
connection_strings = [
    # Formato 1: Con barras invertidas escapadas
    f"Driver={{ODBC Driver 17 for SQL Server}};Server={server};Database={database};Trusted_Connection=yes;",
    # Formato 2: Con barras normales
    f"Driver={{ODBC Driver 17 for SQL Server}};Server=LUX_ALAN/SQLEXPRESS;Database={database};Trusted_Connection=yes;",
    # Formato 3: Solo el nombre del servidor
    f"Driver={{ODBC Driver 17 for SQL Server}};Server=LUX_ALAN;Database={database};Trusted_Connection=yes;",
    # Formato 4: Con parámetros adicionales
    f"Driver={{ODBC Driver 17 for SQL Server}};Server={server};Database={database};Trusted_Connection=yes;TrustServerCertificate=yes;",
]

for i, conn_str in enumerate(connection_strings, 1):
    print(f"\n  Intento {i}:")
    print(f"  {conn_str}")
    try:
        conn = pyodbc.connect(conn_str, timeout=5)
        print(f"  [EXITO] Conexion establecida!")
        cursor = conn.cursor()
        cursor.execute("SELECT @@VERSION")
        version = cursor.fetchone()
        print(f"  SQL Server Version: {version[0]}")
        conn.close()
        break
    except Exception as e:
        error_msg = str(e)
        if "Named Pipes" in error_msg:
            print(f"  [ERROR] Problema con Named Pipes")
        elif "timeout" in error_msg.lower():
            print(f"  [ERROR] Timeout - servidor no responde")
        elif "not found" in error_msg.lower():
            print(f"  [ERROR] Servidor no encontrado")
        else:
            print(f"  [ERROR] {error_msg[:100]}")

# 5. Verificar si el servicio está corriendo
print("\n[5] Verificando servicio SQL Server...")
try:
    import subprocess
    result = subprocess.run(
        ["sc", "query", "MSSQL$SQLEXPRESS"],
        capture_output=True,
        text=True,
        timeout=5
    )
    if "RUNNING" in result.stdout:
        print("[OK] Servicio MSSQL$SQLEXPRESS está corriendo")
    elif "STOPPED" in result.stdout:
        print("[ADVERTENCIA] Servicio MSSQL$SQLEXPRESS está DETENIDO")
        print("Para iniciar: net start MSSQL$SQLEXPRESS")
    else:
        print(f"[INFO] Estado del servicio: {result.stdout}")
except Exception as e:
    print(f"[INFO] No se pudo verificar el servicio: {e}")

print("\n" + "=" * 60)
print("RECOMENDACIONES:")
print("=" * 60)
print("""
1. Asegúrate de que SQL Server esté corriendo:
   - Abre 'Services' (services.msc) en Windows
   - Busca "SQL Server (SQLEXPRESS)"
   - Verifica que esté en estado "Running"

2. Si no está corriendo:
   - Click derecho > Start
   - O usa: net start MSSQL$SQLEXPRESS

3. Si aún no funciona:
   - Verifica el nombre de la instancia en SQL Server Configuration Manager
   - Asegúrate de que TCP/IP esté habilitado
   - Reinicia el servicio

4. Instala ODBC Driver 17 si no está disponible:
   - https://learn.microsoft.com/en-us/sql/connect/odbc/download-odbc-driver-for-sql-server
""")
print("=" * 60)

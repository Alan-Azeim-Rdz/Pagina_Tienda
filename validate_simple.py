#!/usr/bin/env python
"""
Script de validación rápida sin conectar a BD
"""

import sys
import os

sys.path.insert(0, os.path.dirname(__file__))

print("\n" + "="*60)
print("  VALIDACION RAPIDA - STEAM OG")
print("="*60 + "\n")

# 1. Estructura
print("[FS] ESTRUCTURA\n")
required = {
    'app.py': 'file',
    'config.py': 'file',
    'models.py': 'file',
    'db_models.py': 'file',
    'requirements.txt': 'file',
    '.env': 'file',
    'controller/': 'dir',
    'templates/': 'dir',
}

struct_ok = True
for name, type_ in required.items():
    path = os.path.join(os.path.dirname(__file__), name)
    if type_ == 'file' and os.path.isfile(path):
        print(f"  [OK] {name}")
    elif type_ == 'dir' and os.path.isdir(path):
        print(f"  [OK] {name}")
    else:
        print(f"  [FAIL] {name}")
        struct_ok = False

# 2. Imports
print("\n[*] IMPORTACIONES\n")
imports_ok = True
try:
    from config import Config
    print("  [OK] config.Config")
except Exception as e:
    print(f"  [FAIL] config.Config: {e}")
    imports_ok = False

try:
    from db_models import db, Usuario
    print("  [OK] db_models (db + Usuario)")
except Exception as e:
    print(f"  [FAIL] db_models: {e}")
    imports_ok = False

try:
    from app import app
    print("  [OK] app.app")
except Exception as e:
    print(f"  [FAIL] app.app: {e}")
    imports_ok = False

# 3. Blueprints
print("\n[BP] BLUEPRINTS\n")
blueprints_ok = True
try:
    from app import app
    
    expected_blueprints = [
        'account', 'amigos', 'biblioteca', 'carrito',
        'home', 'inventario', 'tienda', 'tienda_items', 'usuarios'
    ]
    
    registered = set()
    for rule in app.url_map.iter_rules():
        if '.' in rule.endpoint:
            bp_name = rule.endpoint.split('.')[0]
            registered.add(bp_name)
    
    for bp in expected_blueprints:
        if bp in registered:
            print(f"  [OK] {bp}")
        else:
            print(f"  [FAIL] {bp} NO REGISTRADO")
            blueprints_ok = False
            
except Exception as e:
    print(f"  [FAIL] Error verificando blueprints: {e}")
    blueprints_ok = False

# Resumen
print("\n" + "="*60)
print("  RESUMEN")
print("="*60 + "\n")

results = {
    "Estructura": struct_ok,
    "Importaciones": imports_ok,
    "Blueprints": blueprints_ok,
}

all_ok = True
for test, result in results.items():
    status = "[OK]" if result else "[FAIL]"
    print(f"  {test:<20} {status}")
    if not result:
        all_ok = False

print("\n" + "="*60)
if all_ok:
    print("  [SUCCESS] Todas las validaciones pasaron!")
    print("  Ejecuta: python app.py")
else:
    print("  [ERROR] Hay problemas que corregir")
print("="*60 + "\n")

sys.exit(0 if all_ok else 1)

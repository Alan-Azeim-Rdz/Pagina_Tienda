#!/usr/bin/env python
"""Script de validacion completa del proyecto Steam OG"""

import sys
import os

sys.path.insert(0, os.path.dirname(__file__))

def test_imports():
    """Prueba que todos los imports funcionan"""
    print("\n[*] IMPORTACIONES\n")
    
    tests = [
        ("config.Config", lambda: __import__('config', fromlist=['Config']).Config),
        ("db_models.db", lambda: __import__('db_models', fromlist=['db']).db),
        ("db_models.Usuario", lambda: __import__('db_models', fromlist=['Usuario']).Usuario),
        ("app.app", lambda: __import__('app', fromlist=['app']).app),
    ]
    
    all_ok = True
    for name, test_func in tests:
        try:
            test_func()
            print(f"  [OK] {name}")
        except Exception as e:
            print(f"  [FAIL] {name}: {str(e)[:80]}")
            all_ok = False
    
    return all_ok

def test_db_connection():
    """Prueba la conexion a BD"""
    print("\n[DB] BASE DE DATOS\n")
    
    try:
        from app import app
        with app.app_context():
            from db_models import db
            result = db.session.execute(__import__('sqlalchemy', fromlist=['text']).text('SELECT 1'))
            print("  [OK] Conexion a BD exitosa")
            return True
    except Exception as e:
        error_msg = str(e)[:100]
        print(f"  [FAIL] {error_msg}")
        return False

def test_blueprints():
    """Prueba que todos los blueprints estan registrados"""
    print("\n[BP] BLUEPRINTS\n")
    
    try:
        from app import app
        
        expected = [
            'account', 'amigos', 'biblioteca', 'carrito', 
            'home', 'inventario', 'tienda', 'tienda_items', 'usuarios'
        ]
        
        registered = [rule.endpoint.split('.')[0] for rule in app.url_map.iter_rules() 
                     if '.' in rule.endpoint and rule.endpoint not in ['static', 'index']]
        
        all_ok = True
        for blueprint_name in expected:
            if any(blueprint_name in reg for reg in registered):
                print(f"  [OK] {blueprint_name}")
            else:
                print(f"  [FAIL] {blueprint_name} NO registrado")
                all_ok = False
        
        return all_ok
    except Exception as e:
        print(f"  [FAIL] Error verificando blueprints: {e}")
        return False

def test_file_structure():
    """Verifica la estructura de archivos"""
    print("\n[FS] ESTRUCTURA\n")
    
    required_files = [
        'app.py', 'config.py', 'models.py', 'db_models.py',
        'requirements.txt', '.env',
    ]
    
    required_dirs = [
        'controller', 'templates',
    ]
    
    all_ok = True
    
    for file in required_files:
        path = os.path.join(os.path.dirname(__file__), file)
        if os.path.exists(path):
            print(f"  [OK] {file}")
        else:
            print(f"  [FAIL] {file} FALTA")
            all_ok = False
    
    for dir in required_dirs:
        path = os.path.join(os.path.dirname(__file__), dir)
        if os.path.isdir(path):
            print(f"  [OK] {dir}/")
        else:
            print(f"  [FAIL] {dir}/ FALTA")
            all_ok = False
    
    return all_ok

def main():
    """Ejecuta todas las pruebas"""
    print("\n" + "="*60)
    print("  VALIDACION - STEAM OG")
    print("="*60)
    
    results = {
        "Estructura": test_file_structure(),
        "Importaciones": test_imports(),
        "Base de Datos": test_db_connection(),
        "Blueprints": test_blueprints(),
    }
    
    print("\n" + "="*60)
    print("  RESUMEN")
    print("="*60 + "\n")
    
    all_passed = True
    for test, result in results.items():
        status = "[OK]" if result else "[FAIL]"
        print(f"  {test:<20} {status}")
        if not result:
            all_passed = False
    
    print("\n" + "="*60)
    
    if all_passed:
        print("  [OK] TODAS LAS VALIDACIONES PASARON!")
        print("  Puedes ejecutar: python app.py")
    else:
        print("  [FAIL] Hay errores que deben corregirse")
    
    print("="*60 + "\n")
    
    return 0 if all_passed else 1

if __name__ == "__main__":
    sys.exit(main())

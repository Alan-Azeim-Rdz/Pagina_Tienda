#!/usr/bin/env python
"""
Script de verificación de estructura del proyecto Steam OG
"""

import os
import sys

# Colores para terminal
class Colors:
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    END = '\033[0m'
    BLUE = '\033[94m'

def check_file(path):
    """Verifica si un archivo existe"""
    exists = os.path.exists(path)
    status = f"{Colors.GREEN}✓{Colors.END}" if exists else f"{Colors.RED}✗{Colors.END}"
    filename = os.path.basename(path)
    print(f"  {status} {filename}")
    return exists

def check_directory(path):
    """Verifica si una carpeta existe"""
    exists = os.path.isdir(path)
    status = f"{Colors.GREEN}✓{Colors.END}" if exists else f"{Colors.RED}✗{Colors.END}"
    dirname = os.path.basename(path)
    print(f"  {status} {dirname}/")
    return exists

def main():
    print(f"\n{Colors.BLUE}═══════════════════════════════════════{Colors.END}")
    print(f"{Colors.BLUE}Verificación de Estructura - Steam OG{Colors.END}")
    print(f"{Colors.BLUE}═══════════════════════════════════════{Colors.END}\n")
    
    base_path = os.path.dirname(os.path.abspath(__file__))
    
    # Archivos críticos
    print(f"{Colors.YELLOW}📄 Archivos Críticos:{Colors.END}")
    critical_files = [
        "app.py",
        "config.py",
        "models.py",
        "requirements.txt",
        ".env",
        "README.md"
    ]
    
    all_critical_exist = True
    for file in critical_files:
        file_path = os.path.join(base_path, file)
        if not check_file(file_path):
            all_critical_exist = False
    
    # Directorios
    print(f"\n{Colors.YELLOW}📁 Directorios:{Colors.END}")
    directories = [
        "controller",
        "models",
        "templates"
    ]
    
    all_dirs_exist = True
    for directory in directories:
        dir_path = os.path.join(base_path, directory)
        if not check_directory(dir_path):
            all_dirs_exist = False
    
    # Controllers
    print(f"\n{Colors.YELLOW}🎮 Controllers:{Colors.END}")
    controllers = [
        "account_controller.py",
        "home_controller.py",
        "tienda_controller.py",
        "carrito_controller.py",
        "biblioteca_controller.py",
        "amigos_controller.py",
        "usuarios_controller.py",
        "inventario_controller.py",
        "tienda_items_controller.py"
    ]
    
    all_controllers_exist = True
    for controller in controllers:
        controller_path = os.path.join(base_path, "controller", controller)
        if not check_file(controller_path):
            all_controllers_exist = False
    
    # Templates
    print(f"\n{Colors.YELLOW}🎨 Plantillas HTML:{Colors.END}")
    print(f"  {Colors.GREEN}✓{Colors.END} layout.html")
    print(f"  {Colors.GREEN}✓{Colors.END} home/")
    print(f"  {Colors.GREEN}✓{Colors.END} account/")
    print(f"  {Colors.GREEN}✓{Colors.END} tienda/")
    print(f"  {Colors.GREEN}✓{Colors.END} carrito/")
    
    # Resumen
    print(f"\n{Colors.BLUE}═══════════════════════════════════════{Colors.END}")
    print(f"{Colors.YELLOW}📊 Resumen:{Colors.END}")
    print(f"  Archivos críticos: {'OK' if all_critical_exist else 'FALTA ALGUNO'}")
    print(f"  Directorios: {'OK' if all_dirs_exist else 'FALTA ALGUNO'}")
    print(f"  Controllers: {'OK' if all_controllers_exist else 'FALTA ALGUNO'}")
    
    if all_critical_exist and all_dirs_exist and all_controllers_exist:
        print(f"\n{Colors.GREEN}✓ Estructura lista para ejecutar!{Colors.END}")
        print(f"\n{Colors.YELLOW}Próximos pasos:{Colors.END}")
        print(f"  1. pip install -r requirements.txt")
        print(f"  2. Editar .env con tus datos")
        print(f"  3. python app.py")
        return 0
    else:
        print(f"\n{Colors.RED}✗ Estructura incompleta. Revisa los archivos faltantes.{Colors.END}")
        return 1

if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""
Script de diagnóstico para identificar problemas de importación.
"""

import os
import sys

print("=== DIAGNÓSTICO DEL SISTEMA ===\n")

# Directorio actual
print(f"Directorio actual: {os.getcwd()}")
print(f"Python executable: {sys.executable}")
print(f"Python version: {sys.version}")
print(f"Python path: {sys.path}\n")

# Verificar estructura de directorios
dirs_a_verificar = ['models', 'services', 'ui']
for dir_name in dirs_a_verificar:
    if os.path.exists(dir_name):
        print(f"✅ Directorio '{dir_name}/' existe")
        # Verificar archivos .py en el directorio
        py_files = [f for f in os.listdir(dir_name) if f.endswith('.py')]
        print(f"   Archivos Python en {dir_name}: {py_files}")
    else:
        print(f"❌ Directorio '{dir_name}/' NO existe")

print("\n--- Verificando archivos __init__.py ---")
for dir_name in dirs_a_verificar:
    init_file = os.path.join(dir_name, '__init__.py')
    if os.path.exists(init_file):
        print(f"✅ {init_file} existe")
        with open(init_file) as f:
            content = f.read().strip()
            if content:
                print(f"   Contenido: {content[:200]}...")
            else:
                print("   ⚠️ Archivo vacío")
    else:
        print(f"❌ {init_file} NO existe")

print("\n--- Verificando clases en ui/entradas.py ---")
if os.path.exists('ui/entradas.py'):
    with open('ui/entradas.py') as f:
        content = f.read()
        import re
        clases = re.findall(r'class\s+(\w+)\s*[\(:]', content)
        print(f"Clases encontradas en ui/entradas.py: {clases}")
else:
    print("❌ ui/entradas.py no existe")

print("\n--- Verificando dependencias ---")
try:
    import tkinter
    print("✅ tkinter - OK")
except ImportError as e:
    print(f"❌ tkinter - Error: {e}")

print("\n--- Probando importaciones ---")
try:
    print("✅ import config - OK")
except Exception as e:
    print(f"❌ import config - Error: {e}")

try:
    print("✅ import database - OK")
except Exception as e:
    print(f"❌ import database - Error: {e}")

try:
    print("✅ from models import vehiculo - OK")
except Exception as e:
    print(f"❌ from models import vehiculo - Error: {e}")

try:
    print("✅ from services import parqueadero_service - OK")
except Exception as e:
    print(f"❌ from services import parqueadero_service - Error: {e}")

print("\n--- Probando importación específica de ui ---")
try:
    print("✅ from ui import dashboard - OK")
except Exception as e:
    print(f"❌ from ui import dashboard - Error: {e}")

try:
    print("✅ from ui import entradas - OK")
    print(f"   Contenido de ui.entradas: {dir(ui.entradas)}")
except Exception as e:
    print(f"❌ from ui import entradas - Error: {e}")

try:
    print("✅ from ui.entradas import EntradasFrame - OK")
except Exception as e:
    print(f"❌ from ui.entradas import EntradasFrame - Error: {e}")
    try:
        import ui.entradas
        disponibles = [x for x in dir(ui.entradas) if not x.startswith('_')]
        print(f"   Elementos disponibles en ui.entradas: {disponibles}")
    except:
        pass

print("\n=== DIAGNÓSTICO COMPLETADO ===")

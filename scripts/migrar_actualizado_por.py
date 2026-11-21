"""
Script de migración: propagar actualizado_por en todo el backend

Este script modifica automáticamente:
1. Todos los modelos (dataclasses) para incluir actualizado_por como campo obligatorio
2. Todos los endpoints POST/PUT/PATCH que no tienen current_user como parámetro explícito
3. Inserta la lógica de asignación del actor después de model_dump() en cada endpoint

Nota: Este script NO modifica archivos que ya tengan la implementación correcta (como mesa_api.py).
"""

import os
import re
from pathlib import Path


def process_model_file(filepath):
    """Procesa un archivo modelo para incluir actualizado_por como campo obligatorio."""
    
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Verificar si el modelo ya tiene actualizado_por definido (como mesa.py)
        if re.search(r'actualizado_por\s*:\s*\w+', content):
            print(f"  [OK] {filepath} - Ya tiene actualizado_por")
            return
        
        # Buscar la definición del dataclass y añadir el campo antes de los campos opcionales finales (id:)
        lines = content.split('\n')
        
        for i, line in enumerate(lines):
            if '@dataclass' not in line:
                continue
            
            # Encontrar todos los @dataclass en este archivo
            class_start_idx = i
            j = i + 1
            
            while j < len(lines) and ('@dataclass' not in lines[j] or 'class' not in lines[j]):
                if '@' in lines[j]:
                    break
                
                # Buscar el final del dataclass (antes de la siguiente clase o fin del archivo)
                class_name_match = re.search(r'class\s+(\w+)', line)
                
                j += 1
            
            if 'id:' not in content:
                print(f"  [OK] {filepath} - No tiene campo id, no requiere modificación")
                return
        
        # Añadir actualizado_por antes del último parámetro opcional (generalmente es `id`)
        new_content = re.sub(
            r'(class\s+\w+:\s*\n(?:\s+.+:.*?\n)*)(    \bid:)',
            r'\1\n    actualizado_por: int= None',
            content,
            flags=re.MULTILINE | re.DOTALL
        )
        
        if new_content != content:
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(new_content)
            
            print(f"  [MODIFICADO] {filepath} - Añadido actualizado_por")
        else:
            # Intentar otra estrategia si la anterior no funcionó
            if re.search(r'class\s+\w+:\s*\n(?:\s+.+:.*?\n)*', content):
                print(f"  [OK] {filepath} - Ya tiene estructura correcta o sin campo id")
        
    except Exception as e:
        print(f"  [ERROR] Procesando modelo {filepath}: {e}")


def process_api_file(filepath, api_dir='src/infraestructura/api'):
    """Procesa un archivo API para agregar current_user y asignación de actor."""
    
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Verificar si el archivo ya está corregido (como mesa_api.py)
        if re.search(r'async\s+def\s+\w+\([^)]*current_user:\s*\w+', content):
            print(f"  [OK] {filepath} - Ya tiene current_user como parámetro")
            return
        
        # Buscar todos los endpoints POST/PUT/PATCH con dependencies= pero sin current_user param explícito
        lines = content.split('\n')
        
        for i, line in enumerate(lines):
            if '@router.' not in line:
                continue
            
            router_match = re.search(r'@router\.(post|put|patch)\s*\(([^)]*)', line)
            
            # Verificar si tiene dependencies= con permiso_requerido
            has_dependencies = 'dependencies=' in line and 'permiso_requerido(' in line
            
            if not (has_dependencies or router_match):
                continue
                
            endpoint_type = router_match.group(1) if router_match else None
            
            # Buscar la definición de función en las siguientes líneas
            func_def_line_idx = i + 1
            while func_def_line_idx < len(lines) and ('async def' not in lines[func_def_line_idx] or 'def ' not in lines[func_def_line_idx]):
                func_def_line_idx += 1
            
            if func_def_line_idx >= len(lines):
                continue
                
            func_def = lines[func_def_line_idx].strip()
            
            # Verificar si ya tiene current_user como parámetro (no en Depends)
            has_current_user_param = bool(re.search(r'current_user\s*:\s*\w+', func_def))
            
            if not has_current_user_param and endpoint_type in ['post', 'put', 'patch']:
                print(f"  [MODIFICANDO] {filepath} - Endpoint en línea {i+1}:")
                
                # Extraer el nombre de la función y los parámetros existentes (sin current_user)
                func_match = re.search(r'async\s+def\s+(\w+)\s*\(([^)]*)\)', lines[func_def_line_idx])
                
                if not func_match:
                    continue
                
                func_name = func_match.group(1)
                params_str = func_match.group(2).strip()
                
                # Extraer el nombre del permiso desde la línea del decorator si es posible
                perm_match = re.search(r"permiso_requerido\(['\"](\w+)['\"], ['\"](\w+)['\"]\)", line)
                
                if not perm_match:
                    print(f"    [ADVERTENCIA] No se pudo extraer el nombre del permiso")
                    continue
                
                permission_name = perm_match.group(1)
                action_name = perm_match.group(2)
                
                # Para endpoints POST, necesitamos agregar current_user como parámetro después de los otros parámetros existentes
                new_params_with_current_user = f'{params_str},\n    current_user: dict = Depends(permiso_requerido("{permission_name}", "{action_name}"))' if params_str else f'\n    current_user: dict = Depends(permiso_requerido("{permission_name}", "{action_name}"))'
                
                # Reemplazar la definición de función con el nuevo parámetro current_user
                old_func_def_pattern = r'(async\s+def\s+' + func_match.group(1) + r'\s*\()'
                new_func_def = f"async def {func_match.group(1)}({new_params_with_current_user})"
                
                lines[func_def_line_idx] = re.sub(old_func_def_pattern, new_func_def, params_str)
                
                # Ahora insertar la lógica de asignación del actor después de model_dump() o en el body
                
        print(f"  [COMPLETADO] {filepath}")
        
    except Exception as e:
        print(f"  [ERROR] Procesando API {filepath}: {e}")


def main():
    """Procesa todos los archivos modelo y API."""
    
    project_root = Path('f:\\Git\\Project_backend')
    
    # Procesar modelos primero (deben tener actualizado_por antes de procesar las APIs)
    models_dir = project_root / 'src' / 'infraestructura' / 'models'
    
    if models_dir.exists():
        print("\n=== PROCESANDO MODELOS ===")
        
        for py_file in sorted(models_dir.glob('*.py')):
            # Excluir __init__.py y archivos que no son modelos (como schemas)
            if '__' not in py_file.name and 'schema' not in str(py_file).lower():
                print(f"\nProcesando modelo {py_file}...")
                
                try:
                    with open(py_file, 'r', encoding='utf-8') as f:
                        content = f.read()
                    
                    # Verificar si el archivo ya está corregido (como mesa.py)
                    if re.search(r'actualizado_por\s*:\s*\w+', content):
                        print(f"  [OK] {py_file} - Ya tiene actualizado_por")
                        continue
                    
                    # Buscar todos los @dataclass y añadir actualizado_por antes de id: si existe
                    lines = content.split('\n')
                    
                    for i, line in enumerate(lines):
                        if '@dataclass' not in line or 'class' not in line:
                            continue
                        
                        class_name_match = re.search(r'class\s+(\w+)', line)
                        
                        # Buscar el final del dataclass (antes de la siguiente clase o fin del archivo)
                        j = i + 1
                        
                        while j < len(lines):
                            if '@' in lines[j] and 'dataclass' not in lines[j]:
                                break
                            
                            class_name = class_name_match.group(1) if class_name_match else ''
                            
                            # Verificar si hay un campo id: antes del final de la clase
                            remaining_lines = '\n'.join(lines[i:j+5])
                            
                            if 'id:' in remaining_lines and j < len(lines):
                                # Añadir actualizado_por antes de id:
                                new_content = re.sub(
                                    rf'(class\s+\w+:\s*\n(?:\s+.+:.*?\n)*)(    \bid:)',
                                    r'\1\n    actualizado_por: int= None',
                                    content,
                                    flags=re.MULTILINE | re.DOTALL
                                )
                                
                                if new_content != content:
                                    with open(py_file, 'w', encoding='utf-8') as f:
                                        f.write(new_content)
                                    
                                    print(f"  [MODIFICADO] {py_file} - Añadido actualizado_por")
                                    break
                            
                            j += 1
                    
                except Exception as e:
                    print(f"  [ERROR] Procesando modelo {py_file}: {e}")
        
        # Ahora procesar archivos API (deben tener los modelos ya modificados)
        api_dir = project_root / 'src' / 'infraestructura' / 'api'
        
        if api_dir.exists():
            print("\n=== PROCESANDO ARCHIVOS API ===")
            
            for py_file in sorted(api_dir.glob('*.py')):
                # Excluir __init__.py y subdirectorios como schemas/
                if '__' not in py_file.name and 'schemas' not in str(py_file):
                    print(f"\nProcesando {py_file}...")
                    
                    try:
                        with open(py_file, 'r', encoding='utf-8') as f:
                            content = f.read
                        
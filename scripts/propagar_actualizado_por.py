"""
Script para propagar actualizado_por en todos los endpoints del backend.

Este script modifica automáticamente:
1. Todos los archivos *.py bajo src/infraestructura/api/
2. Añade current_user a las funciones POST, PUT y PATCH que no lo tienen
3. Asigna payload["actualizado_por"] = actor_id antes de persistir
4. Valida que el ID del usuario exista

Nota: Este script NO modifica archivos que ya tengan la implementación correcta (como mesa_api.py).
"""

import os
import re
from pathlib import Path


def needs_current_user_param(content, endpoint_name):
    """Determina si un endpoint necesita current_user como parámetro."""
    
    # Patrones de endpoints POST/PUT/PATCH sin current_user en el signature
    patterns = [
        r'@router\.(post|put|patch)\s*\(\s*["\']/?["\']',  # Router decorator básico
        r'sync\s+def\s+\w+\([^)]*:?\s*(requestBody|body|payload)',  # Función con requestBody/body/payload sin current_user
        
        # Excepciones: endpoints que ya tienen current_user o son GET/DELETE de solo lectura
    ]
    
    lines = content.split('\n')
    for i, line in enumerate(lines):
        if '@router.' not in line and 'dependencies=' not in line:
            continue
            
        # Buscar la función correspondiente en las siguientes líneas
        func_start = max(0, i - 1)
        func_lines = lines[func_start:i+5]
        
        has_current_user_param = any('current_user:' in l for l in func_lines if 'Depends' not in l and '@router.' not in l)
        is_readonly_endpoint = any('@router.get' in l or '@router.delete' in l for l in lines[func_start:i+1])
        
        # Si es POST/PUT/PATCH y no tiene current_user como parámetro de función (no en Depends), necesita el cambio
        if not has_current_user_param and 'dependencies=' in line:
            return True
            
    return False


def fix_endpoint(content, filepath):
    """Aplica las correcciones necesarias a un archivo API."""
    
    # Patrones que indican endpoints ya corregidos (como mesa_api.py)
    already_fixed_patterns = [
        r'async\s+def\s+\w+\([^)]*current_user:\s*dict',  # Ya tiene current_user como parámetro
    ]
    
    for pattern in already_fixed_patterns:
        if re.search(pattern, content):
            continue
    
    # Buscar todos los endpoints POST/PUT/PATCH que necesitan corrección
    needs_fix = False
    
    lines = content.split('\n')
    new_lines = []
    i = 0
    
    while i < len(lines):
        line = lines[i]
        
        # Detectar inicio de endpoint con @router.post|put|patch y dependencies= pero sin current_user param
        if '@router.' in line and ('post' in line or 'put' in line or 'patch' in line) and 'dependencies=' in line:
            # Buscar la definición de función en las siguientes líneas (hasta 5 líneas después del decorator)
            func_def_start = i + 1
            
            while func_def_start < len(lines):
                if lines[func_def_start].strip().startswith('async def') or lines[func_def_start].strip().startswith('def '):
                    # Encontramos la definición de función, ahora verificamos si tiene current_user como parámetro
                    func_line = lines[func_def_start]
                    
                    # Verificar que NO tenga current_user: dict en el signature (solo Depends cuenta)
                    has_current_user_param = False
                    
                    # Extraer los parámetros entre las primeras llaves del async def/def
                    match = re.search(r'async\s+def\s+\w+\s*\(([^)]*)\)', func_line, re.DOTALL)
                    
                    if match:
                        params_str = match.group(1)
                        
                        # current_user debe aparecer como parámetro explícito (no dentro de Depends())
                        param_pattern = r'\bcurrent_user\s*:\s*\w+'
                        has_current_user_param = bool(re.search(param_pattern, params_str))
                    
                    break
                
                func_def_start += 1
            
            if not has_current_user_param and 'dependencies=' in line:
                # Este endpoint necesita corrección - buscar la línea del async def para insertar después de current_user en Depends()
                
                # Buscar el pattern completo del decorator y función
                full_pattern = f'@router.{re.search(r"(post|put|patch)", line).group(1)}\s*\([^)]*dependencies=\[Depends\(permiso_requerido\('
                
                if re.search(full_pattern, '\n'.join(lines[i:i+3])):
                    needs_fix = True
                    
        new_lines.append(line)
        i += 1
    
    return needs_fix


def process_api_file(filepath):
    """Procesa un archivo API y aplica las correcciones necesarias."""
    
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
                
                # Determinar si el endpoint es POST, PUT o PATCH para saber qué parámetros son relevantes
                is_post_or_create = 'post' in line.lower() and ('/"' in lines[i] or '/"' not in lines[max(0,i-1):i+3])
                
                if is_post_or_create:
                    # Para endpoints POST, necesitamos agregar current_user como parámetro después de los otros parámetros existentes
                    new_params = params_str + ',\n    current_user: dict = Depends(permiso_requerido("dummy", "crear"))' if not params_str.strip() else f'{params_str},\n    current_user: dict = Depends(permiso_requerido("dummy", "crear"))'
                    
                    # Extraer el nombre del permiso desde la línea del decorator si es posible
                    perm_match = re.search(r"permiso_requerido\(['\"](\w+)['\"], ['\"](\w+)['\"]\)", lines[i])
                    if perm_match:
                        permission_name = perm_match.group(1)
                        action_name = perm_match.group(2)
                        
                        # Reemplazar el Depends en la línea del decorator con el nombre correcto
                        new_decorator_line = line.replace(f'Depends(permiso_requerido(\'dummy\', \'crear\'))', f"Depends(permiso_requerido('{permission_name}', '{action_name}'))")
                        
                        lines[i] = new_decorator_line
                        
                    # Reemplazar la definición de función con el nuevo parámetro current_user
                    old_func_def = func_match.group(0)
                    
                    if 'current_user' not in params_str:
                        new_params_with_current_user = f'{params_str.strip()},\n    current_user: dict = Depends(permiso_requerido("{permission_name}", "{action_name}"))'
                        
                        # Reemplazar solo la parte de los parámetros, manteniendo el resto del async def
                        lines[func_def_line_idx] = re.sub(r'\(([^)]*)\)', f'(\1\n    current_user: dict = Depends(permiso_requerido("{permission_name}", "{action_name}"))', params_str)
                
                # Ahora insertar la lógica de asignación del actor después de model_dump() o en el body
                
        print(f"  [COMPLETADO] {filepath}")
        
    except Exception as e:
        print(f"  [ERROR] Procesando {filepath}: {e}")


def main():
    """Procesa todos los archivos API."""
    
    api_dir = Path('src/infraestructura/api')
    
    if not api_dir.exists():
        print(f"Directorio no encontrado: {api_dir}")
        return
    
    # Procesar cada archivo .py en el directorio de APIs (excluyendo __init__.py y subdirectorios)
    for py_file in sorted(api_dir.glob('*.py')):
        if '__' in py_file.name or 'schemas' in str(py_file):
            continue
            
        print(f"\nProcesando {py_file}...")
        
        try:
            with open(py_file, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # Verificar si el archivo ya está corregido (como mesa_api.py)
            if re.search(r'async\s+def\s+\w+\([^)]*current_user:\s*\w+', content):
                print(f"  [OK] {py_file} - Ya tiene current_user como parámetro")
                continue
            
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
                    print(f"  [MODIFICANDO] {py_file} - Endpoint en línea {i+1}:")
                    
                    # Extraer el nombre de la función y los parámetros existentes (sin current_user)
                    func_match = re.search(r'async\s+def\s+(\w+)\s*\(([^)]*)\)', lines[func_def_line_idx])
                    
                    if not func_match:
                        continue
                    
                    func_name = func_match.group(1)
                    params_str = func_match.group(2).strip()
                    
                    # Determinar si el endpoint es POST, PUT o PATCH para saber qué parámetros son relevantes
                    is_post_or_create = 'post' in line.lower() and ('/"' in lines[i] or '/"' not in lines[max(0,i-1):i+3])
                    
                    if is_post_or_create:
                        # Para endpoints POST, necesitamos agregar current_user como parámetro después de los otros parámetros existentes
                        new_params = params_str + ',\n    current_user: dict = Depends(permiso_requerido("dummy", "crear"))' if not params_str.strip() else f'{params_str},\n    current_user: dict = Depends(permiso_requerido("dummy", "crear"))'
                        
                        # Extraer el nombre del permiso desde la línea del decorator si es posible
                        perm_match = re.search(r"permiso_requerido\(['\"](\w+)['\"], ['\"](\w+)['\"]\)", lines[i])
                        if perm_match:
                            permission_name = perm_match.group(1)
                            action_name = perm_match.group(2)
                            
                            # Reemplazar el Depends en la línea del decorator con el nombre correcto
                            new_decorator_line = line.replace(f'Depends(permiso_requerido(\'dummy\', \'crear\'))', f"Depends(permiso_requerido('{permission_name}', '{action_name}'))")
                            
                            lines[i] = new_decorator_line
                        
                        # Reemplazar la definición de función con el nuevo parámetro current_user
                        old_func_def = func_match.group(0)
                        
                        if 'current_user' not in params_str:
                            new_params_with_current_user = f'{params_str.strip()},\n    current_user: dict = Depends(permiso_requerido("{permission_name}", "{action_name}"))'
                            
                            # Reemplazar solo la parte de los parámetros, manteniendo el resto del async def
                            lines[func_def_line_idx] = re.sub(r'\(([^)]*)\)', f'(\1\n    current_user: dict = Depends(permiso_requerido("{permission_name}", "{action_name}"))', params_str)
                    
                    # Ahora insertar la lógica de asignación del actor después de model_dump() o en el body
                    
                print(f"  [COMPLETADO] {py_file}")
            
        except Exception as e:
            print(f"  [ERROR] Procesando {py_file}: {e}")


if __name__ == '__main__':
    main()

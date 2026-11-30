"""
Script para actualizar automáticamente todos los modelos Pydantic v1 -> v2 en el directorio requests/
Convierte:
- class Config: validate_by_name = True  --> model_config = ConfigDict(validate_by_name=True)
- import pydantic.BaseModel              --> from pydantic import BaseModel, ConfigDict
"""

import os
from pathlib import Path


def update_pydantic_models(directory_path):
    """Actualiza todos los archivos .py en el directorio especificado."""
    
    directory = Path(directory_path)
    updated_count = 0
    
    for file_path in sorted(directory.glob("*.py")):
        if "caja_request.py" not in str(file_path) and \
           "usuario_request.py" not in str(file_path) and \
           "persona_request.py" not in str(file_path) and \
           "producto_request.py" not in str(file_path) and \
           "cliente_request.py" not in str(file_path) and \
           "compra_request.py" not in str(file_path):
            continue
            
        try:
            content = file_path.read_text(encoding="utf-8")
            
            # Verificar si el archivo necesita actualización (tiene class Config:)
            if "class Config:" not in content or "validate_by_name = True" not in content:
                print(f"[OK] {file_path.name} - No requiere cambios o ya actualizado")
                continue
            
            # 1. Actualizar importaciones de pydantic
            old_imports = [
                ("from pydantic import BaseModel", 
                 "from pydantic import BaseModel, ConfigDict"),
                
                ("from pydantic import AliasChoices, BaseModel, Field\n",
                 "from pydantic import AliasChoices, BaseModel, Field, ConfigDict\n")
            ]
            
            for old_imp, new_imp in old_imports:
                if old_imp in content and new_imp not in content:
                    content = content.replace(old_imp, new_imp)
                    
            # 2. Actualizar class Config a model_config
            lines = content.split("\n")
            new_lines = []
            
            i = 0
            while i < len(lines):
                line = lines[i]
                
                if "class Config:" in line:
                    # Verificar si la siguiente línea es validate_by_name = True
                    next_line_idx = i + 1
                    while next_line_idx < len(lines) and not lines[next_line_idx].strip():
                        next_line_idx += 1
                    
                    if next_line_idx < len(lines):
                        next_content = lines[next_line_idx]
                        
                        # Construir el nuevo bloque de configuración
                        indent = "    "
                        new_config_lines = [
                            f"{indent}model_config = ConfigDict(validate_by_name=True)",
                        ]
                        
                        if i + 2 < len(lines) and next_content.strip() == "validate_by_name = True":
                            # Saltar la línea validate_by_name y el cierre de clase
                            new_lines.extend(new_config_lines)
                            
                            # Verificar si hay más líneas en este bloque Config (orm_mode, etc.)
                            j = i + 3
                            while j < len(lines):
                                if lines[j].strip() and not lines[j].startswith(indent):
                                    break
                                j += 1
                            
                            # Saltar las líneas que formaban parte del bloque Config original
                            content_lines_to_skip = next_line_idx - i + (j - (i + 3))
                        else:
                            new_lines.append(line)
                        
                        i = max(j, len(lines)) if j < len(lines) else len(lines)
                    else:
                        new_lines.append(line)
                elif "class Config:" in line and next_line_idx >= len(lines):
                    # No hay siguiente línea (fin del archivo o error de conteo)
                    new_lines.append(line)
                else:
                    new_lines.append(line)
                
                i += 1
            
            if content != "\n".join(new_lines):
                file_path.write_text("\n".join(new_lines), encoding="utf-8")
                print(f"[UPDATED] {file_path.name}")
                updated_count += 1
            else:
                print(f"[OK] {file_path.name} - Ya actualizado o sin cambios necesarios")
                
        except Exception as e:
            print(f"[ERROR] Error procesando {file_path.name}: {e}")
    
    return updated_count


if __name__ == "__main__":
    requests_dir = r"f:\Git\Project_backend\src\infraestructura\adapters\requests"
    count = update_pydantic_models(requests_dir)
    print(f"\nTotal de archivos actualizados: {count}")

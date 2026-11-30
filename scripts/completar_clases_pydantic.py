"""
Script para agregar automáticamente la clase UpdateRequest correspondiente después de cada Request principal.
Solo se ejecuta si el archivo tiene model_config pero no tiene una clase UpdateRequest al final.
"""

import re
from pathlib import Path


def add_update_request_class(file_path):
    """Agrega la clase UpdateRequest correspondiente a la última clase Request en un archivo."""
    
    content = file_path.read_text(encoding="utf-8")
    
    # Verificar si ya tiene una clase UpdateRequest al final
    if re.search(r"class \w+Update\(BaseModel\):", content, re.IGNORECASE):
        print(f"[SKIP] {file_path.name} - Ya tiene clases UpdateRequest")
        return False
    
    lines = content.split("\n")
    
    # Buscar todas las líneas que definen una clase Request (no Update) con model_config
    request_classes = []
    i = 0
    while i < len(lines):
        line = lines[i]
        
        if re.match(r"class (\w+)Request\(BaseModel\):", line.strip()):
            class_name_match = re.search(r"class (\w+)Request\(BaseModel\):", line)
            
            # Encontrar el inicio del bloque model_config para esta clase
            j = i + 1
            
            while j < len(lines) and "model_config" not in lines[j]:
                j += 1
            
            if j >= len(lines):
                i += 1
                continue
                
            k = j
            indent_level = None
            
            # Determinar el nivel de indentation del model_config para esta clase
            for m in range(j, min(j + 5, len(lines))):
                stripped = lines[m].strip()
                if stripped.startswith("model_config"):
                    indent_level = len(lines[m]) - len(lines[m].lstrip())
                    
            # Buscar el final de la clase (línea que no empieza con espacios y tiene contenido)
            while k < len(lines):
                next_line = lines[k]
                
                if not next_line.strip():  # Línea vacía, continuar buscando
                    k += 1
                    continue
                    
                current_indent = len(next_line) - len(next_line.lstrip())
                
                # Si la línea no empieza con espacios (es una nueva clase o función a nivel de módulo), es el final
                if current_indent == 0:
                    break
                
                k += 1
            
            class_end_idx = k
            
            # Verificar si hay otra clase Request después de esta (a nivel del mismo módulo)
            has_next_request_at_module_level = False
            
            for n in range(class_end_idx + 1, len(lines)):
                potential_line = lines[n]
                
                if not potential_line.strip():  # Línea vacía, continuar buscando
                    continue
                    
                pot_indent = len(potential_line) - len(potential_line.lstrip())
                
                # Si la línea tiene indentación mayor que 0 (sigue siendo parte del bloque anterior), no es una nueva clase a nivel de módulo
                if pot_indent > 0:
                    continue
                
                # Línea a nivel de módulo, verificar si define otra clase Request principal (no Update)
                stripped = potential_line.strip()
                
                class_match = re.match(r"class (\w+)Request\(BaseModel\):", stripped)
                
                if class_match and not stripped.endswith("Update"):  # No es una clase Update
                    has_next_request_at_module_level = True
                    break
            
            # Si no hay siguiente clase Request a nivel de módulo, agregar la clase UpdateRequest correspondiente
            if not has_next_request_at_module_level:
                current_class_name_match = class_name_match
                
                if current_class_name_match:
                    current_class_name = current_class_name_match.group(1)  # Ejemplo: "CuotaCompra"
                    
                    new_update_class_name = f"{current_class_name}UpdateRequest(BaseModel)"
                    
                    indent = "    "  # Indentación estándar de las clases dentro del archivo
                    
                    update_request_lines = [f"\n\n{indent}class {new_update_class_name}:"]
                    
                    # Extraer los campos de la clase Request principal y crear una versión con todos como opcionales None
                    for field_line in lines[i+1:class_end_idx]:  # Campos de la clase Request principal (excluyendo model_config)
                        if not field_line.strip():  # Línea vacía, saltarla
                            continue
                        
                        stripped_field = field_line.strip()
                        
                        # Si el campo ya tiene un valor por defecto (None o número), mantenerlo como está en UpdateRequest también
                        if "= None" in stripped_field or "=" in stripped_field:
                            update_request_lines.append(field_line)
                        else:  # Campo requerido, convertir a opcional con default None
                            field_name = stripped_field.split(':')[0].strip()
                            
                            # Determinar el tipo del campo (str, int, float, bool, datetime, etc.)
                            type_match = re.search(r":\s*(\w+)", stripped_field)
                            
                            if type_match:
                                field_type = type_match.group(1).strip()
                                
                                if "datetime" in field_type or "date" in field_type:
                                    new_field_line = f"{indent}{field_name}: Optional[{field_type}] = None"
                                elif "str" in field_type:
                                    new_field_line = f"{indent}{field_name}: Optional[str] = None"
                                elif "int" in field_type or "float" in field_type or "bool" in field_type:
                                    # Mantener el tipo numérico pero con default None
                                    new_field_line = f"{indent}{field_name}: Optional[{field_type}] = None"
                                else:  # Tipo List, Dict o otros tipos complejos
                                    new_field_line = stripped_field  # No modificar campos de tipos complejos por ahora
                            else:
                                new_field_line = field_line  # Si no se puede determinar el tipo, mantener original
                        
                        update_request_lines.append(new_field_line)
                    
                    config_indent = indent + "    "
                    update_request_lines.extend([f"{config_indent}model_config = ConfigDict(validate_by_name=True)", f"\n"])
                    
                    new_content = content[:class_end_idx] + "".join(update_request_lines) + "\n" + content[class_end_idx:]
                    
                    file_path.write_text(new_content, encoding="utf-8")
                    
                    print(f"[UPDATED] {file_path.name} - Agregada clase UpdateRequest para {current_class_name}")
                    return True
        
        i += 1
    
    # Si no se encontró ninguna clase Request con model_config o no se pudo agregar una UpdateRequest
    if not has_next_request_at_module_level:
        print(f"[SKIP] {file_path.name} - No se encontraron clases Request para actualizar")
    
    return False


def main():
    """Procesa todos los archivos en el directorio especificado."""
    
    requests_dir = r"f:\Git\Project_backend\src\infraestructura\adapters\requests"
    directory = Path(requests_dir)
    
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
            if add_update_request_class(file_path):
                updated_count += 1
                
        except Exception as e:
            print(f"[ERROR] Error procesando {file_path.name}: {e}")
    
    return updated_count


if __name__ == "__main__":
    count = main()
    print(f"\nTotal de archivos actualizados con clases UpdateRequest: {count}")

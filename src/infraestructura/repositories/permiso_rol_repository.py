from typing import Optional, Union

from src.shell.adapters.database.generic_crud import get, insert, update
from src.shell.utils import normalizar_booleanos, prepararPayloadDb

from ..models.permiso_rol import PermisoRol


async def obtenerPermisoRol(filtros: Optional[dict] = None, limite: int = 100, offset: int = 0, columnas: str = "*"):
    # Se usa '*' en lugar de un embed relacional ('permisos(estado)') porque
    # si la FK no está definida como constraint en la BD, PostgREST devuelve
    # el objeto anidado como None en todas las filas, lo que hacía que el
    # filtrado en la capa service descartara todos los registros.
    return await get('permisos_roles', filtros, limite, offset, columns=columnas)


async def actualizarPermisoRol(datos: Union[PermisoRol, dict], id: Optional[int] = None):
    payload = prepararPayloadDb(datos)
    
    # Normalizar los booleanos (crear, editar, eliminar, leer) a BIT (0 o 1)
    payload = normalizar_booleanos(
        payload,
        ['crear', 'editar', 'eliminar', 'leer'],
        on_insert=id is None,
    )

    if id is None:
        return await insert('permisos_roles', payload)
    return await update('permisos_roles', id, payload)


async def obtenerPermisosPorRol(id_rol: int):
    """Obtiene todos los permisos asignados a un rol específico."""
    asignaciones = await get('permisos_roles', {'id_rolfk': id_rol}, limit=1000)
    if not asignaciones:
        return asignaciones

    ids_permisos = {
        asignacion.get('id_permisofk')
        for asignacion in asignaciones
        if asignacion.get('id_permisofk') is not None
    }
    permisos = await get('permisos', {'id': list(ids_permisos)}, limit=1000)
    permisos_por_id = {permiso.get('id'): permiso for permiso in permisos}

    return [
        {
            **asignacion,
            'permisos': permisos_por_id.get(asignacion.get('id_permisofk')),
        }
        for asignacion in asignaciones
    ]


async def obtenerRolesPorPermiso(id_permiso: int):
    """Obtiene todos los roles que tienen asignado un permiso específico."""
    return await get('permisos_roles', {'id_permisofk': id_permiso}, limit=1000, columns="*, roles(nombre), permisos(estado)")

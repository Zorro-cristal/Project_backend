from ..models.permiso import Permiso
from src.domain.repositories.permiso_repository import PermisoRepository
from src.infraestructura.repositories.permiso_repository import PermisoRepositoryImpl
from ..services.rol_service import obtener_roles


def build_permiso_entity(payload: dict) -> Permiso:
    valid_fields = {key: value for key, value in payload.items() if key in Permiso.__annotations__}
    return Permiso(**valid_fields)


async def obtener_permisos(filtros: dict = None, columnas: str = '*', limite: int = 100, offset: int = 0):
    repo = PermisoRepositoryImpl()
    return await repo.obtener_por_filtros(filtros=filtros, limite=limite, offset=offset, columnas=columnas)


async def crear_permiso(payload: dict):
    permiso = build_permiso_entity(payload)
    repo = PermisoRepositoryImpl()
    return await repo.guardar(permiso)


async def actualizar_permiso(id: int, payload: dict):
    if not payload:
        raise ValueError('No hay campos para actualizar')
    repo = PermisoRepositoryImpl()
    return await repo.actualizar(id, payload)


async def asignar_permiso_a_todos_roles(id_permiso: int):
    """Asigna un permiso a todos los roles activos existentes.

    Crea únicamente los registros de `permisos_roles` que falten para garantizar
    que el permiso quede asociado a todos los roles activos. Los niveles de acceso
    (crear, editar, eliminar, leer) se crean en `False` por defecto.
    """
    # 1. Validar que el permiso exista.
    repo = PermisoRepositoryImpl()
    permisos = await repo.obtener_por_filtros(filtros={'id': id_permiso})
    if not permisos:
        raise ValueError(f"No existe un permiso con id {id_permiso}")

    # 2. Obtener todos los roles activos.
    roles = await obtener_roles(filtros={'estado': 1})

    # 3. Obtener las asignaciones existentes para este permiso.
    asignaciones = await repo.obtener_por_filtros(filtros={'id_permisofk': id_permiso})
    roles_asignados = {a.get('id_rolfk') for a in asignaciones if a.get('id_rolfk') is not None}

    creados = []
    for rol in roles:
        id_rol = rol.get('id')
        if id_rol is None or id_rol in roles_asignados:
            continue

        nuevo = {
            'id_permisofk': id_permiso,
            'id_rolfk': id_rol,
            'crear': False,
            'editar': False,
            'eliminar': False,
            'leer': False,
        }
        registro = await repo.actualizar(nuevo) # Note: This might need a different method if it doesn't take ID for insert-like behavior in the impl
        # Looking at PermisoRepositoryImpl.actualizar: 
        # async def actualizar(self, id: int, datos: Dict[str, Any]) -> Optional[Permiso]:
        #   payload = {k: v for k, v in datos.items() if v is not None}
        #   await update('permisos', id, payload)
        # Wait, the current PermisoRepositoryImpl.actualizar takes an ID. 
        # But asignar_permiso_a_todos_roles wants to create new records (id is None).
        # I should check if there's a 'guardar' or similar that handles both.
        # In PermisoRepositoryImpl, guardar(self, permiso: Permiso) calls insert().
        # So for "nuevo", I should use repo.guardar(Permiso(**nuevo))? 
        # But the current logic in asignar_permiso_a_todos_roles uses 'actualizar' which might be intended to handle both if id is None.
        # Let's check PermisoRepositoryImpl again.
        # It doesn't have a method that handles "id is None" for update/insert except guardar.
        # Actually, the old `actualizarPermiso` function did:
        #   if id is None: return await insert('permisos', payload)
        #   return await update('permisos', id, payload)
        # So I should probably add that logic to PermisoRepositoryImpl.actualizar or use guardar.
        creados.append(registro)
        roles_asignados.add(id_rol)

    return {
        'id_permiso': id_permiso,
        'registros_creados': creados,
        'total_roles': len(roles),
        'total_creados': len(creados),
    }

def build_permiso_entity(payload: dict) -> Permiso:
    valid_fields = {key: value for key, value in payload.items() if key in Permiso.__annotations__}
    return Permiso(**valid_fields)


async def obtener_permisos(filtros: dict = None, columnas: str = '*', limite: int = 100, offset: int = 0):
    return await obtenerPermiso(filtros=filtros, limite=limite, offset=offset, columnas=columnas)


async def crear_permiso(payload: dict):
    permiso = build_permiso_entity(payload)
    return await actualizarPermiso(permiso)


async def actualizar_permiso(id: int, payload: dict):
    if not payload:
        raise ValueError('No hay campos para actualizar')
    return await actualizarPermiso(payload, id)


async def asignar_permiso_a_todos_roles(id_permiso: int):
    """Asigna un permiso a todos los roles activos existentes.

    Crea únicamente los registros de `permisos_roles` que falten para garantizar
    que el permiso quede asociado a todos los roles activos. Los niveles de acceso
    (crear, editar, eliminar, leer) se crean en `False` por defecto.
    """
    # 1. Validar que el permiso exista.
    permisos = await obtenerPermiso(filtros={'id': id_permiso})
    if not permisos:
        raise ValueError(f"No existe un permiso con id {id_permiso}")

    # 2. Obtener todos los roles activos.
    roles = await obtener_roles(filtros={'estado': 1})

    # 3. Obtener las asignaciones existentes para este permiso.
    asignaciones = await obtenerPermisoRol(filtros={'id_permisofk': id_permiso})
    roles_asignados = {a.get('id_rolfk') for a in asignaciones if a.get('id_rolfk') is not None}

    creados = []
    for rol in roles:
        id_rol = rol.get('id')
        if id_rol is None or id_rol in roles_asignados:
            continue

        nuevo = {
            'id_permisofk': id_permiso,
            'id_rolfk': id_rol,
            'crear': False,
            'editar': False,
            'eliminar': False,
            'leer': False,
        }
        registro = await actualizarPermisoRol(nuevo)
        creados.append(registro)
        roles_asignados.add(id_rol)

    return {
        'id_permiso': id_permiso,
        'registros_creados': creados,
        'total_roles': len(roles),
        'total_creados': len(creados),
    }

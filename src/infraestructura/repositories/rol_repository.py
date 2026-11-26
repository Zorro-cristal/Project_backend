from typing import Any, Dict, List, Optional, Union

from src.domain.entities.rol import Rol
from src.domain.repositories.rol_repository import RolRepository
from src.shell.adapters.database.generic_crud import get, insert, update
from src.shell.utils import prepararPayloadDb


class RolRepositoryImpl(RolRepository):
    async def obtener_por_id(self, id: int) -> Optional[Rol]:
        results = await get('roles', {'id': id}, 1, 0, columns='*')
        if not results:
            return None
        item = results[0]
        return Rol(
            id=item.get("id"),
            nombre=item.get("nombre"),
            observacion=item.get("observacion", ""),
            estado=item.get("estado")
        )

    async def obtener_por_filtros(
        self, 
        filtros: Optional[dict] = None, 
        limite: Optional[int] = 100, 
        offset: Optional[int] = 0,
        columnas: str = "*"
    ) -> List[Rol]:
        results = await get('roles', filtros, limite, offset, columns=columnas)
        return [
            Rol(
                id=item.get("id"),
                nombre=item.get("nombre"),
                observacion=item.get("observacion", ""),
                estado=item.get("estado")
            ) for item in results
        ]

    async def guardar(self, rol: Rol) -> Rol:
        payload = prepararPayloadDb(rol)
        result = await insert('roles', payload)
        return Rol(
            id=result.get("id"),
            nombre=rol.nombre,
            observacion=rol.observacion,
            estado=rol.estado
        )

    async def actualizar(self, id: int, datos: Dict[str, Any]) -> Optional[Rol]:
        payload = prepararPayloadDb(datos)
        result = await update('roles', id, payload)
        return Rol(
            id=id,
            nombre=datos.get("nombre", ""),
            observacion=datos.get("observacion", ""),
            estado=datos.get("estado", 1)
        )


async def obtenerRol(
    filtros: Optional[Dict[str, Any]] = None,
    limite: int = 100,
    offset: int = 0,
    columnas: str = "*",
) -> List[Dict[str, Any]]:
    repo = RolRepositoryImpl()
    roles = await repo.obtener_por_filtros(filtros, limite, offset)
    return [
        {
            "id": rol.id,
            "nombre": rol.nombre,
            "observacion": rol.observacion,
            "estado": rol.estado,
        }
        for rol in roles
    ]


async def actualizarRol(datos: Union[Rol, Dict[str, Any]], id: Optional[int] = None):
    repo = RolRepositoryImpl()
    if isinstance(datos, Rol):
        return await repo.guardar(datos)

    if id is None:
        rol = Rol(
            nombre=datos.get("nombre", ""),
            observacion=datos.get("observacion", ""),
            estado=datos.get("estado", 1),
        )
        return await repo.guardar(rol)

    return await repo.actualizar(id, datos)


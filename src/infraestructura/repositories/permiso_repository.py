import re
from typing import Any, Dict, List, Optional, Union

from src.domain.entities.permiso import Permiso
from src.domain.repositories.permiso_repository import PermisoRepository
from src.shell.adapters.database.generic_crud import get, insert, update
from src.shell.utils import prepararPayloadDb


def _modulo_variantes(valor: str) -> set[str]:
    texto = re.sub(r"[^a-z0-9]+", "", str(valor or "").lower())
    variantes = {texto}
    for sufijo in ("es", "s"):
        if texto.endswith(sufijo) and len(texto) > len(sufijo):
            variantes.add(texto[: -len(sufijo)])
    return variantes


class PermisoRepositoryImpl(PermisoRepository):
    async def obtener_por_id(self, id: int) -> Optional[Permiso]:
        results = await get('permisos', {'id': id}, 1, 0)
        if not results:
            return None
        item = results[0]
        return Permiso(
            id=item.get('id'),
            nombre=item.get('nombre'),
            estado=item.get('estado'),
        )

    async def obtener_por_filtros(
        self,
        filtros: Optional[Dict[str, Any]] = None,
        limite: Optional[int] = 100,
        offset: Optional[int] = 0,
    ) -> List[Permiso]:
        results = await get('permisos', filtros, limite, offset)
        return [
            Permiso(
                id=item.get('id'),
                nombre=item.get('nombre'),
                estado=item.get('estado'),
            )
            for item in results
        ]

    async def guardar(self, permiso: Permiso) -> Permiso:
        payload = {'nombre': permiso.nombre, 'estado': permiso.estado}
        result = await insert('permisos', payload)
        return Permiso(
            id=result.get('id'),
            nombre=permiso.nombre,
            estado=permiso.estado,
        )

    async def actualizar(self, id: Optional[int], datos: Dict[str, Any]) -> Optional[Permiso]:
        payload = {k: v for k, v in datos.items() if v is not None}
        if id is None:
            result = await insert('permisos', payload)
            return Permiso(
                id=result.get("id"),
                nombre=datos.get('nombre'),
                estado=datos.get('estado', 1),
            )
        await update('permisos', id, payload)
        return Permiso(
            id=id,
            nombre=datos.get('nombre'),
            estado=datos.get('estado', 1),
        )

    async def tiene_permiso(self, id_rol: int, modulo: str, accion: str) -> bool:
        registros = await get(
            'permisos_roles',
            {'id_rolfk': id_rol},
            limit=1000,
            columns='*, permisos(nombre, estado)',
        )

        modulo_variantes = _modulo_variantes(modulo)
        accion_norm = str(accion or '').strip().lower()

        for registro in registros or []:
            permisos = registro.get('permisos') or {}
            nombre_permiso = str(permisos.get('nombre') or '').strip()
            nombre_variantes = _modulo_variantes(nombre_permiso)
            if not (modulo_variantes & nombre_variantes) or permisos.get('estado') != 1:
                continue

            valor = registro.get(accion_norm)
            if valor is True or valor == 1 or valor == 'True' or valor == 'true' or valor == '1':
                return True

        return False

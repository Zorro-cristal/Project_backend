from typing import Any, Dict, List, Optional, Union

from src.domain.entities.usuario import Usuario
from src.domain.repositories.usuario_repository import UsuarioRepository
from src.shell.adapters.database.generic_crud import get, insert, update
from src.shell.utils import normalizar_booleanos, prepararPayloadDb


class UsuarioRepositoryImpl(UsuarioRepository):
    async def obtener_por_id(self, id: int) -> Optional[Usuario]:
        results = await get('usuarios', filters={"id": id})
        if not results:
            return None
        item = results[0]
        return Usuario(
            id=item.get("id"),
            alias=item.get("alias"),
            contra=item.get("contra"),
            estado=item.get("estado"),
            fecha_creado=item.get("fecha_creado"),
            id_rolfk=item.get("id_rolfk"),
            id_personafkfk=item.get("id_personafk"),
            actualizado_por=item.get("actualizado_por")
        )

    async def obtener_por_filtros(
        self, 
        filtros: Optional[Dict[str, Any]] = None, 
        limite: Optional[int] = 100, 
        offset: Optional[int] = 0
    ) -> List[Usuario]:
        results = await get('usuarios', filtros, limite, offset)
        return [
            Usuario(
                id=item.get("id"),
                alias=item.get("alias"),
                contra=item.get("contra"),
                estado=item.get("estado"),
                fecha_creado=item.get("fecha_creado"),
                id_rolfk=item.get("id_rolfk"),
                id_personafkfk=item.get("id_personafk"),
                actualizado_por=item.get("actualizado_por")
            ) for item in results
        ]

    async def guardar(self, usuario: Usuario) -> Usuario:
        payload = {
            "alias": usuario.alias,
            "contra": usuario.contra,
            "estado": usuario.estado,
            "id_rolfk": usuario.id_rolfk,
            "id_personafkfk": usuario.id_personafkfk,
            "actualizado_por": usuario.actualizado_por
        }

        if usuario.id is None:
            result = await insert('usuarios', payload)
            return Usuario(
                id=result.get("id"),
                alias=usuario.alias,
                contra=usuario.contra,
                estado=usuario.estado,
                fecha_creado="N/A",
                id_rolfk=usuario.id_rolfk,
                id_personafkfk=usuario.id_personafkfk,
                actualizado_por=usuario.actualizado_por
            )
        else:
            result = await update('usuarios', usuario.id, payload)
            return Usuario(
                id=usuario.id,
                alias=usuario.alias,
                contra=usuario.contra,
                estado=usuario.estado,
                fecha_creado="N/A",
                id_rolfk=usuario.id_rolfk,
                id_personafkfk=usuario.id_personafkfk,
                actualizado_por=usuario.actualizado_por
            )

    async def actualizar(self, id: int, datos: Dict[str, Any]) -> Optional[Usuario]:
        payload = {k: v for k, v in datos.items() if v is not None}
        result = await update('usuarios', id, payload)
        return Usuario(
            id=id,
            alias=datos.get("alias"),
            contra=datos.get("contra"),
            estado=datos.get("estado", 1),
            fecha_creado="N/A",
            id_rolfk=datos.get("id_rolfk"),
            id_personafkfk=datos.get("id_personafk"),
            actualizado_por=datos.get("actualizado_por")
        )


async def obtenerUsuarios(
    filtros: Optional[Dict[str, Any]] = None,
    limite: int = 100,
    offset: int = 0,
    columnas: str = "*",
    incluir_contra: bool = False,
) -> List[Dict[str, Any]]:
    repo = UsuarioRepositoryImpl()
    usuarios = await repo.obtener_por_filtros(filtros, limite, offset)
    resultado = []
    for usuario in usuarios:
        usuario_data = {
            "id": usuario.id,
            "alias": usuario.alias,
            "estado": usuario.estado,
            "fecha_creado": usuario.fecha_creado,
            "id_rolfk": usuario.id_rolfk,
            "id_personafk": usuario.id_personafkfk,
            "actualizado_por": usuario.actualizado_por,
        }
        if incluir_contra:
            usuario_data["contra"] = usuario.contra
        resultado.append(usuario_data)
    return resultado


async def actualizarUsuario(datos: Union[Usuario, Dict[str, Any]], id: Optional[int] = None):
    repo = UsuarioRepositoryImpl()

    if isinstance(datos, Usuario):
        return await repo.guardar(datos)

    if id is None:
        usuario = Usuario(
            id=None,
            alias=datos.get("alias"),
            contra=datos.get("contra"),
            estado=datos.get("estado", 1),
            fecha_creado="N/A",
            id_rolfk=datos.get("id_rolfk"),
            id_personafkfk=datos.get("id_personafk"),
            actualizado_por=datos.get("actualizado_por"),
        )
        return await repo.guardar(usuario)

    return await repo.actualizar(id, datos)
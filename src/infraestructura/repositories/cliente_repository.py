from typing import Any, Dict, List, Optional

from src.domain.entities.cliente import Cliente
from src.domain.repositories.cliente_repository import ClienteRepository
from src.shell.adapters.database.generic_crud import get, insert, update
from src.shell.utils import normalizar_booleanos, prepararPayloadDb


class ClienteRepositoryImpl(ClienteRepository):
    async def obtener_por_id(self, id: int) -> Optional[Cliente]:
        joins = [{
            "table": "personas",
            "foreign_key": "id_personafk",
            "primary_key": "cedula",
            "type": "LEFT",
            "result_key": "personas",
            "columns": {
                "cedula": "cedula",
                "nombres": "nombres",
                "apellidos": "apellidos",
                "telefono": "telefono",
            },
        }]
        results = await get('clientes', filters={"id": id}, joins=joins)
        if not results:
            return None
        item = results[0]
        return Cliente(
            id=item.get("id"),
            id_personafk=item.get("id_personafk"),
            ruc=item.get("ruc"),
            razon_social=item.get("razon_social"),
            persona_fisica=item.get("persona_fisica"),
            fecha_creado=item.get("fecha_creado"),
            actualizado_por=item.get("actualizado_por"),
            personas=item.get("personas")
        )

    async def obtener_por_filtros(
        self, 
        filtros: Optional[Dict[str, Any]] = None, 
        limite: Optional[int] = 100, 
        offset: Optional[int] = 0
    ) -> List[Cliente]:
        joins = [{
            "table": "personas",
            "foreign_key": "id_personafk",
            "primary_key": "cedula",
            "type": "LEFT",
            "result_key": "personas",
            "columns": {
                "cedula": "cedula",
                "nombres": "nombres",
                "apellidos": "apellidos",
                "telefono": "telefono",
            },
        }]
        results = await get(
            'clientes',
            filtros,
            limite,
            offset,
            joins=joins,
        )
        return [
            Cliente(
                id=item.get("id"),
                id_personafk=item.get("id_personafk"),
                ruc=item.get("ruc"),
                razon_social=item.get("razon_social"),
                persona_fisica=item.get("persona_fisica"),
                fecha_creado=item.get("fecha_creado"),
                actualizado_por=item.get("actualizado_por"),
                personas=item.get("personas")
            ) for item in results
        ]

    async def guardar(self, cliente: Cliente) -> Cliente:
        payload = {
            "id_personafk": cliente.id_personafk,
            "ruc": cliente.ruc,
            "razon_social": cliente.razon_social,
            "persona_fisica": cliente.persona_fisica,
            "actualizado_por": cliente.actualizado_por
        }

        if cliente.id is None:
            result = await insert('clientes', payload)
            return Cliente(
                id=result.get("id"),
                id_personafk=cliente.id_person_afk,
                ruc=cliente.ruc,
                razon_social=cliente.razon_social,
                persona_fisica=cliente.persona_fisica,
                fecha_creado="N/A", 
                actualizado_por=cliente.actualizado_por
            )
        else:
            result = await update('clientes', cliente.id, payload)
            return Cliente(
                id=cliente.id,
                id_personafk=cliente.id_person_afk,
                ruc=cliente.ruc,
                razon_social=cliente.razon_social,
                persona_fisica=cliente.persona_fisica,
                fecha_creado="N/A",
                actualizado_por=cliente.actualizado_por
            )

    async def actualizar(self, id: int, datos: Dict[str, Any]) -> Optional[Cliente]:
        payload = {k: v for k, v in datos.items() if v is not None}
        result = await update('clientes', id, payload)
        return Cliente(
            id=id,
            id_personafk=datos.get("id_personafk"),
            ruc=datos.get("ruc"),
            razon_social=datos.get("razon_social"),
            persona_fisica=datos.get("persona_fisica"),
            fecha_creado="N/A",
            actualizado_por=datos.get("actualizado_por")
        )


async def obtenerCliente(filtros: Optional[Dict[str, Any]] = None, limite: int = 100, offset: int = 0, columnas: str = "*"):
    repo = ClienteRepositoryImpl()
    clientes = await repo.obtener_por_filtros(filtros, limite, offset)
    return [
        {
            "id": cliente.id,
            "id_personafk": cliente.id_personafk,
            "ruc": cliente.ruc,
            "razon_social": cliente.razon_social,
            "persona_fisica": cliente.persona_fisica,
            "fecha_creado": cliente.fecha_creado,
            "actualizado_por": cliente.actualizado_por,
            "personas": cliente.personas,
        }
        for cliente in clientes
    ]


async def actualizarCliente(datos, id: Optional[int] = None):
    repo = ClienteRepositoryImpl()

    if hasattr(datos, "id_personafk") and isinstance(datos, Cliente):
        return await repo.guardar(datos)

    if id is None:
        cliente = Cliente(
            id=None,
            id_personafk=datos.get("id_personafk"),
            ruc=datos.get("ruc"),
            razon_social=datos.get("razon_social"),
            persona_fisica=datos.get("persona_fisica"),
            fecha_creado="N/A",
            actualizado_por=datos.get("actualizado_por"),
        )
        return await repo.guardar(cliente)

    return await repo.actualizar(id, datos)

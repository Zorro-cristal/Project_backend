from abc import ABC
from typing import Any, Dict, List, Optional, Union

from src.domain.entities.producto import Producto
from src.domain.repositories.producto_repository import ProductoRepository
from src.shell.adapters.database.generic_crud import get, insert, update
from src.shell.utils import normalizar_booleanos, prepararPayloadDb


def _producto_desde_db(item: Dict[str, Any]) -> Producto:
    campos = Producto.__dataclass_fields__
    return Producto(**{campo: item[campo] for campo in campos if campo in item})


class ProductoRepositoryImpl(ProductoRepository):
    async def obtener_por_filtros(
        self, 
        filtros: Optional[Dict[str, Any]] = None, 
        limite: Optional[int] = 100, 
        offset: Optional[int] = 0, 
        columnas: str = "*"
    ) -> List[Producto]:
        # Si la consulta ya incluye detalles_producto, evitamos añadir las marcas explícitamente 
        # para prevenir el error de "table name specified more than once" en Postgrest.
        if "detalles_producto" in columnas.lower():
            results = await get('productos', filtros, limite, offset, columns=columnas)
            return [_producto_desde_db(item) for item in results]
        
        joins = []

        # Si no incluye detalles, añadimos las marcas (quitamos categorías por petición del usuario).
        if columnas == "*":
            joins.append({
                "table": "marcas",
                "foreign_key": "id_marcafk",
                "primary_key": "id",
                "type": "LEFT",
            })

        # Para otros casos de columnas personalizadas sin detalles_producto, concatenamos marcas.
        if "marcas" not in columnas.lower():
            joins.append({
                "table": "marcas",
                "foreign_key": "id_marcafk",
                "primary_key": "id",
                "type": "LEFT",
            })

        results = await get(
            'productos', 
            filtros, 
            limite, 
            offset, 
            columns=columnas if len(joins) == 0 else f"{columnas}, marcas(id_marcafk:id, marca_nombre:nombre, marca_estado:estado)",
            joins=joins if len(joins) > 0 else None,
        )
        return [_producto_desde_db(item) for item in results]

    async def obtener_por_id(self, id: int) -> Optional[Producto]:
        results = await self.obtener_por_filtros(filtros={"id": id}, columnas='*, detalles_producto(*)')
        return results[0] if results else None

    async def obtener_detalles_por_producto(self, producto_id: int) -> List[Dict[str, Any]]:
        # Lista de detalles_producto asociados a un producto
        return await get('detalles_producto', filters={"id_productofk": producto_id}, limit=100, offset=0, columns='*')

    async def guardar(self, producto: Producto) -> Producto:
        campos_excluir = ['categoria', 'marca', 'detalles_producto', 'ingredientes']

        # Prepara el payload (excluye campos compuestos)
        payload = prepararPayloadDb({
            "nombre": producto.nombre,
            "descripcion": producto.descripcion,
            "impuesto": producto.impuesto,
            "pesable": producto.pesable,
            "costeo": producto.costeo,
            "unidad_medida": producto.unidad_medida,
            "id_categoriafk": producto.id_categoriafk,
            "id_marcafk": producto.id_marcafk,
            "estado": producto.estado,
            "es_ingrediente": producto.es_ingrediente,
            "es_comida": producto.es_comida,
            "actualizado_por": producto.actualizado_por
        }, exclude_fields=campos_excluir)

        # Si es una actualización (id no es None), filtra los valores None para no sobrescribir datos existentes.
        if producto.id is not None:
            payload = {k: v for k, v in payload.items() if v is not None}

        payload = normalizar_booleanos(
            payload,
            ['pesable', 'perecedero', 'es_ingrediente', 'es_comida'],
            on_insert=producto.id is None,
        )

        if producto.id is None:
            result = await insert('productos', payload)
            # Asumimos que el resultado contiene el ID generado
            return Producto(**{**payload, "id": result.get("id")})
        else:
            result = await update('productos', producto.id, payload)
            return Producto(**{**payload, "id": producto.id})

    async def actualizar(self, id: int, datos: Dict[str, Any]) -> Optional[Producto]:
        campos_excluir = ['categoria', 'marca', 'detalles_producto', 'ingredientes']

        # Prepara el payload (excluye campos compuestos)
        payload = prepararPayloadDb(datos, exclude_fields=campos_excluir)

        # Si es una actualización (id no es None), filtra los valores None para no sobrescribir datos existentes.
        if id is not None:
            payload = {k: v for k, v in payload.items() if v is not None}

        payload = normalizar_booleanos(
            payload,
            ['pesable', 'perecedero', 'es_ingrediente', 'es_comida'],
            on_insert=False,
        )

        result = await update('productos', id, payload)
        return Producto(**{**payload, "id": id})


def _producto_a_dict(producto: Producto) -> dict:
    return {
        "id": producto.id,
        "nombre": producto.nombre,
        "descripcion": producto.descripcion,
        "impuesto": producto.impuesto,
        "pesable": producto.pesable,
        "perecedero": getattr(producto, "perecedero", False),
        "costeo": producto.costeo,
        "unidad_medida": producto.unidad_medida,
        "id_categoriafk": producto.id_categoriafk,
        "id_marcafk": producto.id_marcafk,
        "estado": producto.estado,
        "es_ingrediente": producto.es_ingrediente,
        "es_comida": producto.es_comida,
        "actualizado_por": producto.actualizado_por,
    }


async def obtenerProducto(filtros: Optional[Dict[str, Any]] = None, limite: int = 100, offset: int = 0, columnas: str = "*"):
    repo = ProductoRepositoryImpl()
    productos = await repo.obtener_por_filtros(filtros, limite, offset, columnas)
    return [_producto_a_dict(producto) for producto in productos]


async def obtenerProductoConDetallesProducto(id_producto: int):
    repo = ProductoRepositoryImpl()
    producto = await repo.obtener_por_id(id_producto)
    return _producto_a_dict(producto) if producto else None


async def obtenerDetallesProducto(id_producto: int):
    repo = ProductoRepositoryImpl()
    return await repo.obtener_detalles_por_producto(id_producto)


async def actualizarProducto(datos: Union[Producto, Dict[str, Any]], id: Optional[int] = None):
    repo = ProductoRepositoryImpl()

    if isinstance(datos, Producto):
        producto_guardado = await repo.guardar(datos)
        return _producto_a_dict(producto_guardado)

    payload = {k: v for k, v in dict(datos).items() if v is not None}
    if id is None:
        producto = Producto(
            id=None,
            nombre=payload.get("nombre"),
            descripcion=payload.get("descripcion"),
            impuesto=payload.get("impuesto"),
            pesable=payload.get("pesable", False),
            perecedero=payload.get("perecedero", False),
            costeo=payload.get("costeo"),
            unidad_medida=payload.get("unidad_medida"),
            id_categoriafk=payload.get("id_categoriafk"),
            id_marcafk=payload.get("id_marcafk"),
            estado=payload.get("estado", 1),
            es_ingrediente=payload.get("es_ingrediente"),
            es_comida=payload.get("es_comida"),
            actualizado_por=payload.get("actualizado_por"),
        )
        producto_guardado = await repo.guardar(producto)
        return _producto_a_dict(producto_guardado)

    producto_actualizado = await repo.actualizar(id, payload)
    return _producto_a_dict(producto_actualizado) if producto_actualizado else None

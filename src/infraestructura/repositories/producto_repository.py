from abc import ABC
from typing import Any, Dict, List, Optional, Union

from src.domain.entities.producto import Producto
from src.domain.repositories.producto_repository import ProductoRepository
from src.shell.adapters.database.generic_crud import get, insert, update
from src.shell.utils import normalizar_booleanos, prepararPayloadDb


def _producto_desde_db(item: Dict[str, Any]) -> Producto:
    campos = Producto.__dataclass_fields__
    datos = {campo: item[campo] for campo in campos if campo in item}
    marca = item.get("marca")
    if marca is None and item.get("_marca_id") is not None:
        marca = {
            "id": item["_marca_id"],
            "nombre": item.get("_marca_nombre"),
            "estado": item.get("_marca_estado"),
        }
    datos["marca"] = marca
    return Producto(**datos)


def _productos_desde_db(items: List[Dict[str, Any]], incluir_detalles: bool) -> List[Producto]:
    productos: Dict[Any, Dict[str, Any]] = {}
    for item in items:
        producto_id = item.get("id")
        producto = productos.get(producto_id)
        if producto is None:
            producto = dict(item)
            if incluir_detalles:
                producto["detalles_producto"] = []
            productos[producto_id] = producto

        if incluir_detalles and item.get("_detalle_cod_barra") is not None:
            producto["detalles_producto"].append({
                "cod_barra": item["_detalle_cod_barra"],
                "unidad_por_lote": item.get("_detalle_unidad_por_lote"),
                "color": item.get("_detalle_color"),
                "tamanho": item.get("_detalle_tamanho"),
                "id_productofk": item.get("_detalle_id_productofk"),
                "fecha_creado": item.get("_detalle_fecha_creado"),
                "actualizado_por": item.get("_detalle_actualizado_por"),
            })

    return [_producto_desde_db(item) for item in productos.values()]


class ProductoRepositoryImpl(ProductoRepository):
    async def obtener_por_filtros(
        self, 
        filtros: Optional[Dict[str, Any]] = None, 
        limite: Optional[int] = 100, 
        offset: Optional[int] = 0, 
        columnas: str = "*"
    ) -> List[Producto]:
        joins = [{
            "table": "marcas",
            "foreign_key": "id_marcafk",
            "primary_key": "id",
            "type": "LEFT",
            "columns": {
                "id": "_marca_id",
                "nombre": "_marca_nombre",
                "estado": "_marca_estado",
            },
        }]
        incluir_detalles = "detalles_producto" in columnas.lower()
        if incluir_detalles:
            joins.append({
                "table": "detalles_producto",
                "foreign_key": "id",
                "primary_key": "id_productofk",
                "type": "LEFT",
                "columns": {
                    "cod_barra": "_detalle_cod_barra",
                    "unidad_por_lote": "_detalle_unidad_por_lote",
                    "color": "_detalle_color",
                    "tamanho": "_detalle_tamanho",
                    "id_productofk": "_detalle_id_productofk",
                    "fecha_creado": "_detalle_fecha_creado",
                    "actualizado_por": "_detalle_actualizado_por",
                },
            })

        results = await get(
            'productos', 
            filtros, 
            limite, 
            offset, 
            columns=columnas,
            joins=joins,
        )
        return _productos_desde_db(results, incluir_detalles)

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
        **({"marca": producto.marca} if producto.marca is not None else {}),
        **(
            {"detalles_producto": producto.detalles_producto}
            if producto.detalles_producto is not None
            else {}
        ),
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

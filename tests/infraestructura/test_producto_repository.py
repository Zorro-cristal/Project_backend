import asyncio
import sqlite3

from src.shell.flujo.producto import consultarProducto

from src.shell.flujo.producto.consultarProducto import obtener_productos_con_detalles
from src.shell.adapters.database import generic_crud


def test_obtener_producto_incluye_marca_y_detalles_en_el_mismo_join(monkeypatch):
    connection = sqlite3.connect(":memory:", check_same_thread=False)
    connection.execute(
        "CREATE TABLE productos (id INTEGER, nombre TEXT, descripcion TEXT, "
        "impuesto INTEGER, pesable INTEGER, perecedero INTEGER, costeo INTEGER, "
        "unidad_medida TEXT, id_marcafk INTEGER, id_categoriafk INTEGER, estado INTEGER, "
        "es_ingrediente INTEGER, es_comida INTEGER, actualizado_por INTEGER)"
    )
    connection.execute(
        "CREATE TABLE marcas (id INTEGER, nombre TEXT, estado INTEGER)"
    )
    connection.execute(
        "CREATE TABLE detalles_producto (cod_barra TEXT, unidad_por_lote INTEGER, "
        "color TEXT, tamanho INTEGER, id_productofk INTEGER, fecha_creado TEXT, "
        "actualizado_por INTEGER)"
    )
    connection.execute(
        "INSERT INTO productos (id, nombre, impuesto, pesable, perecedero, costeo, "
        "unidad_medida, id_marcafk, estado) "
        "VALUES (7, 'Producto 7', 10, 0, 0, 1, 'unidad', 3, 1)"
    )
    connection.execute(
        "INSERT INTO marcas (id, nombre, estado) VALUES (3, 'Marca 3', 1)"
    )
    connection.execute(
        "INSERT INTO detalles_producto (cod_barra, unidad_por_lote, color, tamanho, "
        "id_productofk, fecha_creado, actualizado_por) "
        "VALUES ('ABC', 12, 'azul', 42, 7, '2026-01-01', 5)"
    )
    executed_statements = []
    connection.set_trace_callback(executed_statements.append)
    monkeypatch.setattr(generic_crud, "get_turso_connection", lambda: connection)

    async def no_op(detalles):
        return detalles

    async def no_op_productos(productos):
        return None

    monkeypatch.setattr(consultarProducto, "attach_precios_a_detalles", no_op)
    monkeypatch.setattr(consultarProducto, "_attach_stock_a_detalles", no_op)
    monkeypatch.setattr(
        consultarProducto, "_attach_produccion_posible_a_detalles", no_op_productos
    )

    productos = asyncio.run(
        consultarProducto.obtener_productos_con_detalles(
            incluir_precios=True, incluir_detalles=True
        )
    )

    assert productos[0]["marca"] == {
        "id": 3,
        "nombre": "Marca 3",
        "estado": 1,
    }
    assert productos[0]["detalles_producto"] == [{
        "cod_barra": "ABC",
        "unidad_por_lote": 12,
        "color": "azul",
        "tamanho": 42,
        "id_productofk": 7,
        "fecha_creado": "2026-01-01",
        "actualizado_por": 5,
    }]
    selects = [statement for statement in executed_statements if statement.startswith("SELECT")]
    assert len(selects) == 1
    assert "LEFT JOIN \"marcas\"" in selects[0]
    assert "LEFT JOIN \"detalles_producto\"" in selects[0]

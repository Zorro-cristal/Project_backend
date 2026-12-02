import asyncio
import sqlite3

from src.infraestructura.repositories import proveedor_repository
from src.shell.adapters.database import generic_crud


def test_obtener_proveedor_incluye_persona_en_el_mismo_join(monkeypatch):
    connection = sqlite3.connect(":memory:", check_same_thread=False)
    connection.execute(
        "CREATE TABLE proveedores (id INTEGER, id_personafk INTEGER, razon_social TEXT, "
        "ruc INTEGER, correo TEXT, estado INTEGER)"
    )
    connection.execute(
        "CREATE TABLE personas (cedula INTEGER, nombres TEXT, apellidos TEXT, telefono INTEGER)"
    )
    connection.execute(
        "INSERT INTO proveedores VALUES (5, 10, 'Proveedor Uno', 123, 'correo@test', 1)"
    )
    connection.execute(
        "INSERT INTO personas VALUES (10, 'Ana', 'Pérez', 12345)"
    )
    statements = []
    connection.set_trace_callback(statements.append)
    monkeypatch.setattr(generic_crud, "get_turso_connection", lambda: connection)

    proveedores = asyncio.run(proveedor_repository.obtenerProveedor())

    assert proveedores[0]["personas"] == {
        "cedula": 10,
        "nombres": "Ana",
        "apellidos": "Pérez",
        "telefono": 12345,
    }
    selects = [statement for statement in statements if statement.startswith("SELECT")]
    assert len(selects) == 1
    assert 'LEFT JOIN "personas"' in selects[0]

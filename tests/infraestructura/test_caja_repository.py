import asyncio
import sqlite3

from src.infraestructura.repositories import caja_repository
from src.shell.adapters.database import generic_crud


def test_obtener_caja_incluye_usuario_y_persona_en_el_mismo_join(monkeypatch):
    connection = sqlite3.connect(":memory:", check_same_thread=False)
    connection.execute(
        "CREATE TABLE cajas (id INTEGER, fecha_cierre TEXT, monto_apertura REAL, "
        "id_usuariofk INTEGER)"
    )
    connection.execute(
        "CREATE TABLE usuarios (id INTEGER, id_personafk INTEGER, alias TEXT, "
        "estado INTEGER, contra TEXT)"
    )
    connection.execute(
        "CREATE TABLE personas (cedula INTEGER, nombres TEXT, apellidos TEXT, telefono INTEGER)"
    )
    connection.execute(
        "INSERT INTO cajas VALUES (1, NULL, 100, 2)"
    )
    connection.execute(
        "INSERT INTO usuarios VALUES (2, 10, 'usuario', 1, 'secreto')"
    )
    connection.execute(
        "INSERT INTO personas VALUES (10, 'Ana', 'Pérez', 12345)"
    )
    statements = []
    connection.set_trace_callback(statements.append)
    monkeypatch.setattr(generic_crud, "get_turso_connection", lambda: connection)

    cajas = asyncio.run(caja_repository.obtenerCaja())

    assert cajas[0]["usuario"] == {
        "id": 2,
        "alias": "usuario",
        "estado": 1,
        "id_personafk": 10,
        "personas": {
            "cedula": 10,
            "nombres": "Ana",
            "apellidos": "Pérez",
            "telefono": 12345,
        },
    }
    assert "contra" not in cajas[0]["usuario"]
    selects = [statement for statement in statements if statement.startswith("SELECT")]
    assert len(selects) == 1
    assert 'LEFT JOIN "usuarios"' in selects[0]
    assert 'LEFT JOIN "personas"' in selects[0]

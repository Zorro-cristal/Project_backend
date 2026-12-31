import asyncio
from unittest.mock import AsyncMock

from src.infraestructura.repositories import venta_repository


def test_actualizar_venta_incluye_local_fk_en_insert(monkeypatch):
    insert = AsyncMock(return_value={"id": 42})
    monkeypatch.setattr(venta_repository, "insert", insert)

    venta = asyncio.run(
        venta_repository.actualizarVenta(
            {
                "fecha": "2026-12-23",
                "tipo_credito": 0,
                "estado": 1,
                "id_clientefk": 1,
                "id_localfk": 7,
                "id_secuencias_ventafk": 3,
            }
        )
    )

    assert insert.await_args.args[0] == "ventas"
    assert insert.await_args.args[1]["id_localfk"] == 7
    assert venta.id == 42
    assert venta.id_local == 7
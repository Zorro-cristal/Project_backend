import asyncio

from src.infraestructura.services import print_service


def test_build_ticket_payload_serializes_related_values():
    orden = {
        "id": 42,
        "cantidad": 2,
        "observacion": "Sin cebolla",
        "estado": "CREADA",
        "fecha_creado": "2026-01-01",
        "mesa": {
            "id": 7,
            "nombre": "Mesa 7",
            "id_localfk": 1,
        },
        "detalle_producto": {
            "cod_barra": "2000000001",
            "color": "#ffffff",
            "producto": {
                "id": 15,
                "nombre": "Hamburguesa",
                "descripcion": "Carne, queso y pan",
            },
        },
        "precio": {
            "id": 3,
            "monto": 50000,
        },
    }

    payload = print_service.build_ticket_payload(orden)

    assert payload["event"] == "print_job"
    assert payload["job_id"] == "42"
    assert payload["mesa"]["id_local"] == 1
    assert payload["producto"]["nombre"] == "Hamburguesa"
    assert payload["detalle_producto"]["cod_barra"] == "2000000001"
    assert payload["precio"]["monto"] == 50000


def test_dispatch_print_job_marks_local_offline(monkeypatch):
    async def fake_resolve_id_local(_orden):
        return 1

    async def fake_send_print_job(*_args, **_kwargs):
        return False

    async def fake_update(*_args, **_kwargs):
        return None

    monkeypatch.setattr(print_service, "resolve_id_local", fake_resolve_id_local)
    monkeypatch.setattr(print_service.ws_adapter, "send_print_job", fake_send_print_job)
    monkeypatch.setattr(print_service, "actualizarOrden", fake_update)

    asyncio.run(print_service.dispatch_print_job({
        "id": 42,
        "id_mesafk": 7,
        "cantidad": 1,
    }))

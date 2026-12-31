import asyncio
from dataclasses import replace
from unittest.mock import AsyncMock

from src.domain.entities.venta import Venta as VentaDomain
from src.infraestructura.adapters.requests.venta_request import VentaBase
from src.infraestructura.api import venta_api
from src.infraestructura.repositories import venta_repository
from src.infraestructura.services import pago_venta_service, venta_service


def _venta_payload():
    return {
        "fecha": "2026-12-23",
        "tipo_credito": 0,
        "estado": 1,
        "id_clientefk": 1,
        "id_localfk": 1,
        "id_cajafk": 1,
        "id_secuencias_ventafk": 1,
    }


def test_venta_service_builds_domain_entity_for_repository(monkeypatch):
    insert = AsyncMock(return_value={"id": 42})
    monkeypatch.setattr(venta_repository, "insert", insert)
    venta = venta_service.build_venta_entity(_venta_payload())

    resultado = asyncio.run(venta_repository.actualizarVenta(venta))

    assert isinstance(venta, VentaDomain)
    assert insert.await_args.args[1]["id_localfk"] == 1
    assert insert.await_args.args[1]["id_cajafk"] == 1
    assert resultado.id == 42
    assert resultado.id_cliente == 1


def test_actualizar_cod_num_no_requiere_datos_de_respuesta(monkeypatch):
    update = AsyncMock(return_value={})
    monkeypatch.setattr(venta_repository, "update", update)

    resultado = asyncio.run(
        venta_repository.actualizarVenta({"cod_num": "001-001-000001"}, 42)
    )

    assert update.await_args.args == (
        "ventas",
        42,
        {"cod_num": "001-001-000001"},
    )
    assert resultado.cod_num == "001-001-000001"
    assert resultado.local is None
    assert resultado.vendedor is None
    assert resultado.monto_total is None


def test_crear_venta_persiste_entidad_y_recupera_su_id(monkeypatch):
    venta_guardada = []

    async def actualizar_venta(venta):
        assert isinstance(venta, VentaDomain)
        venta_guardada.append(venta)
        return replace(venta, id=42)

    monkeypatch.setattr(venta_service, "validar_fk_existente", AsyncMock())
    monkeypatch.setattr(venta_service, "obtener_cajas", AsyncMock(return_value=[]))
    monkeypatch.setattr(venta_service, "actualizarVenta", actualizar_venta)

    resultado = asyncio.run(
        venta_service.crear_venta(
            _venta_payload(),
            _ya_procesado=True,
        )
    )

    assert resultado.id == 42
    assert venta_guardada[0].id_local == 1


def test_post_venta_usa_usuario_autenticado_para_auditoria(monkeypatch):
    crear_venta = AsyncMock(return_value={"id": 42})
    monkeypatch.setattr(venta_api, "crear_venta", crear_venta)
    request = VentaBase(
        fecha="2026-12-23",
        id_clientefk=1,
        id_localfk=1,
        id_cajafk=1,
    )

    asyncio.run(venta_api.agregarVentaApi(request, current_user={"id": 17}))

    assert crear_venta.await_args.args[0]["actualizado_por"] == 17


def test_crear_venta_resuelve_vendedor_desde_usuario_autenticado(monkeypatch):
    obtener_vendedores = AsyncMock(return_value=[{"id": 9}])
    payload = _venta_payload()
    payload.pop("id_secuencias_ventafk")
    monkeypatch.setattr(venta_service, "validar_fk_existente", AsyncMock())
    monkeypatch.setattr(venta_service, "obtener_cajas", AsyncMock(return_value=[{"id_usuariofk": 100}]))
    monkeypatch.setattr(venta_service, "obtener_vendedores", obtener_vendedores)
    monkeypatch.setattr(venta_service, "actualizarVenta", AsyncMock(return_value=replace(
        venta_service.build_venta_entity(_venta_payload()),
        id=42,
    )))

    asyncio.run(
        venta_service.crear_venta(
            {
                **payload,
                "cod_num": "001-001-000001",
                "actualizado_por": 17,
            },
            _ya_procesado=True,
        )
    )

    assert obtener_vendedores.await_args.args[0] == {"id_usuariofk": 17}


def test_crear_venta_guarda_detalle_con_id_de_venta(monkeypatch):
    venta_guardada = replace(
        venta_service.build_venta_entity(_venta_payload()),
        id=42,
    )
    detalle = {
        "cantidad": 2,
        "precio": 14000,
        "descuento": 0,
        "id_detalleproductofk": "000001",
    }
    guardar_detalle = AsyncMock()
    monkeypatch.setattr(venta_service, "validar_fk_existente", AsyncMock())
    monkeypatch.setattr(venta_service, "obtener_cajas", AsyncMock(return_value=[]))
    monkeypatch.setattr(venta_service, "actualizarVenta", AsyncMock(return_value=venta_guardada))
    monkeypatch.setattr(venta_service, "crear_detalle_venta", guardar_detalle)
    monkeypatch.setattr(venta_service, "desreservar_stock_para_venta", AsyncMock())

    resultado = asyncio.run(
        venta_service.crear_venta(
            {
                **_venta_payload(),
                "detalles_venta": [detalle],
            },
            _ya_procesado=True,
        )
    )

    assert resultado.id == 42
    assert guardar_detalle.await_args.args[0] == {
        **detalle,
        "id_ventafk": 42,
    }


def test_actualizar_venta_preserva_id_caja(monkeypatch):
    actualizar = AsyncMock()
    monkeypatch.setattr(venta_service, "validar_fk_existente", AsyncMock())
    monkeypatch.setattr(venta_service, "actualizarVenta", actualizar)

    asyncio.run(
        venta_service.actualizar_venta(
            42,
            {
                "id_clientefk": 1,
                "id_localfk": 1,
                "id_cajafk": 1,
            },
        )
    )

    assert actualizar.await_args.args[0]["id_cajafk"] == 1


def test_crear_venta_contado_lee_id_de_resultado_entidad(monkeypatch):
    venta_guardada = replace(
        venta_service.build_venta_entity(_venta_payload()),
        id=42,
    )
    validar_fk = AsyncMock()
    crear_venta = AsyncMock(return_value=venta_guardada)
    registrar_pago = AsyncMock()
    monkeypatch.setattr(venta_service, "validar_fk_existente", validar_fk)
    monkeypatch.setattr(venta_service, "crear_venta", crear_venta)
    monkeypatch.setattr(pago_venta_service, "registrar_pago_contado", registrar_pago)

    resultado = asyncio.run(
        venta_service.crear_venta_contado(
            {
                **_venta_payload(),
                "monto_total": 28000,
            }
        )
    )

    assert registrar_pago.await_args.kwargs["id_venta"] == 42
    assert resultado["venta"] is venta_guardada

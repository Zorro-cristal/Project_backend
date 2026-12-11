from src.shell.utils import attach_related

from ..models.detalle_venta import Detalle_venta
from ..repositories.detalle_venta_repository import (actualizarDetalleVenta,
                                                     obtenerDetalleVenta)
from ..repositories.venta_repository import obtenerVenta
from .caja_service import obtener_cajas
from .producto_service import obtener_productos
from .usuario_service import obtener_usuarios


def build_detalle_venta_entity(payload: dict) -> Detalle_venta:
    valid_fields = {key: value for key, value in payload.items() if key in Detalle_venta.__annotations__}
    return Detalle_venta(**valid_fields)


async def attach_related_data(detalles: list[dict]) -> list[dict]:
    detalles = await attach_related(detalles, 'id_productofk', obtener_productos, 'id', 'id', 'producto')
    detalles = await attach_related(detalles, 'id_ventafk', obtenerVenta, 'id', 'id', 'venta')

    ventas = [detalle['venta'] for detalle in detalles if detalle.get('venta')]
    ventas = await attach_related(ventas, 'id_cajafk', obtener_cajas, 'id', 'id', 'caja')

    cajas = [venta['caja'] for venta in ventas if venta.get('caja')]
    cajas = await attach_related(cajas, 'id_usuariofk', obtener_usuarios, 'id', 'id', 'usuario')

    for detalle in detalles:
        venta = detalle.get('venta')
        caja = venta.get('caja') if venta else None
        detalle['vendedor'] = caja.get('usuario') if caja else None

    return detalles


async def obtener_detalle_ventas(filtros: dict = None, columnas: str = '*', limite: int = 100, offset: int = 0):
    detalles = await obtenerDetalleVenta(filtros=filtros, limite=limite, offset=offset, columnas=columnas)
    if not detalles:
        return detalles
    return await attach_related_data(detalles)


async def crear_detalle_venta(payload: dict):
    detalle = build_detalle_venta_entity(payload)
    return await actualizarDetalleVenta(detalle)


async def actualizar_detalle_venta(id: int, payload: dict):
    if not payload:
        raise ValueError('No hay campos para actualizar')
    return await actualizarDetalleVenta(payload, id)

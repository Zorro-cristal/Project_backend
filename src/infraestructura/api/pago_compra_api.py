from fastapi import APIRouter, Depends, HTTPException, Query

from src.infraestructura.api.dependencies import permiso_requerido
from src.infraestructura.adapters.requests.pago_compra_request import PagoCompraRequest

from ..repositories.pago_compra_repository import (
    actualizarPagoCompra, obtenerPagoCompra, obtenerPagosPorCompraId,
    obtenerTotalPagadoPorCompraId)
from ..services.cuota_compra_service import recalcular_estado_cuotas

router = APIRouter()


@router.post("/", dependencies=[Depends(permiso_requerido('Pagos_compra', 'crear'))], summary="Registrar pago compra", description="Registra un pago para una compra.")
async def registrarPagoCompraApi(requestBody: PagoCompraRequest, current_user: dict = Depends(permiso_requerido('Pagos_compra', 'crear'))):
    payload = requestBody.model_dump(exclude_unset=True)

    # Propagar el actor autenticado antes de persistir (no debe ser editable por cliente)
    if "actualizado_por" not in payload or payload["actualizado_por"] is None:
        id_usuariofk = current_user.get("id")
        if id_usuariofk is None:
            raise HTTPException(status_code=401, detail="No se pudo determinar el usuario autenticado.")
        payload["actualizado_por"] = id_usuariofk

    try:
        from datetime import datetime, timezone

        fecha = payload.get('fecha')
        if fecha is None:
            fecha = datetime.now(timezone.utc)
        if isinstance(fecha, datetime):
            fecha = fecha.isoformat()

        pago_data = {
            'estado': 1,
            'tipo': payload['tipo'],
            'monto': payload['monto'],
            'fecha': fecha,
            'id_comprafk': payload['id_comprafk'],
            'id_cajafk': payload['id_cajafk'],
        }
        resultado = await actualizarPagoCompra(pago_data)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))

    return {"message": resultado}


@router.get("/{id}/pagos", dependencies=[Depends(permiso_requerido('Pagos_compra', 'leer'))], summary="Obtener pagos compra", description="Obtiene todos los pagos de una compra.")
async def obtenerPagosPorCompraApi(id: int):
    pagos = await obtenerPagosPorCompraId(id)
    return {"message": pagos if pagos else []}


@router.get("/{id}/total", dependencies=[Depends(permiso_requerido('Pagos_compra', 'leer'))], summary="Obtener total pagado compra", description="Obtiene el total pagado de una compra.")
async def obtenerTotalPagadoCompraApi(id: int):
    total = await obtenerTotalPagadoPorCompraId(id)
    return {"message": {"id_compra": id, "total_pagado": total}}


@router.patch("/{id}/anular", dependencies=[Depends(permiso_requerido('Pagos_compra', 'eliminar'))], summary="Anular pago compra", description="Anula un pago de compra (cambia estado a inactivo).")
async def anularPagoCompraApi(id: int, current_user: dict = Depends(permiso_requerido('pago', 'eliminar'))):
    # Recalcular saldos si existe la compra asociada
    pago = await obtenerPagoCompra({'id': id})
    
    actor_id = current_user.get("id")
    if actor_id is None:
        raise HTTPException(status_code=401, detail="No se pudo determinar el usuario autenticado.")
    
    resultado = await actualizarPagoCompra({'estado': 0}, id)

    if pago and pago[0].get('id_comprafk'):
        total_pagado = await obtenerTotalPagadoPorCompraId(pago[0]['id_comprafk'])
        await recalcular_estado_cuotas(pago[0]['id_comprafk'], total_pagado)

    return {"message": resultado}


@router.post("/{id}/recalcular-saldos", dependencies=[Depends(permiso_requerido('Pagos_compra', 'leer'))], summary="Recalcular saldos compra", description="Recalcula los saldos de una compra usando lógica FIFO.")
async def recalcularSaldosCompraApi(id: int):
    total_pagado = await obtenerTotalPagadoPorCompraId(id)
    resultado = await recalcular_estado_cuotas(id, total_pagado)
    return {"message": resultado}

from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query

from src.infraestructura.adapters.requests.detalle_compra_request import (
    DetalleCompraRequest, DetalleCompraUpdateRequest)
from src.infraestructura.api.dependencies import permiso_requerido

from ..models.detalle_compra import Detalle_compra
from ..repositories.detalle_compra_repository import (actualizarDetalleCompra,
                                                      obtenerDetalleCompra)
from ..services.stock_service import obtener_stocks

router = APIRouter()


@router.put("/{id}", dependencies=[Depends(permiso_requerido('Compras', 'editar'))], summary="Actualizar detalle de compra", description="Actualiza un detalle de compra existente por su ID.")
async def actualizarDetalleCompraApi(id: int, requestBody: DetalleCompraUpdateRequest, current_user: dict = Depends(permiso_requerido('Compras', 'editar'))):
    payload = requestBody.model_dump(exclude_unset=True)
    actor_id = current_user.get("id")
    if actor_id is None:
        raise HTTPException(status_code=401, detail="No se pudo determinar el usuario autenticado.")
    payload["actualizado_por"] = actor_id
    if not payload:
        raise HTTPException(status_code=400, detail="No hay campos para actualizar")
    result = await actualizarDetalleCompra(payload, id)
    return {"message": result}


@router.patch("/{id}", dependencies=[Depends(permiso_requerido('Compras', 'editar'))], summary="Actualizar detalle de compra parcialmente", description="Actualiza parcialmente un detalle de compra existente por su ID.")
async def patchDetalleCompraApi(id: int, requestBody: DetalleCompraUpdateRequest, current_user: dict = Depends(permiso_requerido('Compras', 'editar'))):
    payload = requestBody.model_dump(exclude_unset=True)
    actor_id = current_user.get("id")
    if actor_id is None:
        raise HTTPException(status_code=401, detail="No se pudo determinar el usuario autenticado.")
    payload["actualizado_por"] = actor_id
    return await actualizarDetalleCompraApi(id, requestBody)


@router.post("/", dependencies=[Depends(permiso_requerido('Compras', 'crear'))], summary="Crear detalle de compra", description="Crea un nuevo detalle de compra.")
async def agregarDetalleCompraApi(requestBody: DetalleCompraRequest, current_user: dict = Depends(permiso_requerido('Compras', 'crear'))):
    payload = requestBody.model_dump()
    actor_id = current_user.get("id")
    if actor_id is None:
        raise HTTPException(status_code=401, detail="No se pudo determinar el usuario autenticado.")
    payload["actualizado_por"] = actor_id
    valid_fields = {
        key: value
        for key, value in payload.items()
        if key in Detalle_compra.__annotations__
    }
    result = await actualizarDetalleCompra(Detalle_compra(**valid_fields))
    return {"message": result}


@router.get("/", dependencies=[Depends(permiso_requerido('Compras', 'leer'))], summary="Obtener detalles de compra", description="Obtiene una lista de detalles de compra con filtros opcionales.")
async def obtenerDetalleComprasApi(
    id: Optional[int] = Query(None, description="Filtrar detalles de compra por ID"),
    id_comprafk: Optional[int] = Query(None, description="Filtrar detalles por ID de compra"),
    id_stockfk: Optional[int] = Query(None, description="Filtrar detalles por ID de stock"),
    limit: int = Query(100, ge=0, description="Cantidad máxima de registros a devolver"),
    offset: int = Query(0, ge=0, description="Offset desde el cual devolver registros, por defecto 0"),
):
    filtros = {}
    if id is not None:
        filtros["id"] = id
    if id_comprafk is not None:
        filtros["id_comprafk"] = id_comprafk
    if id_stockfk is not None:
        filtros["id_stockfk"] = id_stockfk

    result = await obtenerDetalleCompra(filtros=filtros, columnas='*', limite=limit, offset=offset)
    return {"message": result}


@router.get("/{id}", dependencies=[Depends(permiso_requerido('Compras', 'leer'))], summary="Obtener detalle de compra por ID", description="Obtiene un detalle de compra específico por su ID.")
async def obtenerDetalleCompraPorIdApi(id: int):
    filtros = {"id": id}
    result = await obtenerDetalleCompra(filtros=filtros)
    if not result:
        return {"message": f"Detalle de compra con ID {id} no encontrado"}
    return {"message": result[0] if isinstance(result, list) else result}


@router.get("/Compras/{id_compra}/detalles", dependencies=[Depends(permiso_requerido('Compras', 'leer'))], summary="Obtener subproductos de compra", description="Obtiene solo los detalles de compra (detalle_compra) asociados a una compra.")
async def obtenerDetallesCompraApi(id_compra: int):
    filtros = {"id_comprafk": id_compra}
    result = await obtenerDetalleCompra(filtros=filtros)
    return {"message": result}


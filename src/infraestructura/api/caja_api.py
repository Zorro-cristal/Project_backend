from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query

from src.infraestructura.api.dependencies import permiso_requerido
from src.infraestructura.adapters.requests.caja_request import (CajaRequest,
                                                      CajaUpdateRequest)

from ..services.caja_service import (actualizar_caja, crear_caja,
                                     obtener_caja_por_id_con_movimientos,
                                     obtener_cajas)

router = APIRouter()


@router.put("/{id}", dependencies=[Depends(permiso_requerido('Cajas', 'editar'))], summary="Actualizar cajas", description="Actualiza una caja existente por su ID.")
async def actualizarCajaApi(id: int, requestBody: CajaUpdateRequest):
    payload = requestBody.model_dump(exclude_unset=True)
    try:
        result = await actualizar_caja(id, payload)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    return {"message": result}


@router.patch("/{id}", dependencies=[Depends(permiso_requerido('Cajas', 'editar'))], summary="Actualizar cajas parcialmente", description="Actualiza parcialmente una caja existente por su ID.")
async def patchCajaApi(id: int, requestBody: CajaUpdateRequest):
    return await actualizarCajaApi(id, requestBody)


@router.post("/", dependencies=[Depends(permiso_requerido('Cajas', 'crear'))], summary="Crear cajas", description="Crea una nueva caja.")
async def agregarCajaApi(requestBody: CajaRequest, current_user: dict = Depends(permiso_requerido('Cajas', 'crear'))):
    payload = requestBody.model_dump()
    actor_id = current_user.get("id")
    if actor_id is None:
        raise HTTPException(status_code=401, detail="No se pudo determinar el usuario autenticado.")
    payload["actualizado_por"] = actor_id
    try:
        result = await crear_caja(payload)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    return {"message": result}


@router.get("/", dependencies=[Depends(permiso_requerido('Cajas', 'leer'))], summary="Obtener cajas", description="Obtiene una lista de cajas con filtros opcionales.")
async def obtenerCajasApi(
    id: Optional[str] = Query(None, description="Filtrar cajas por ID"),
    id_usuariofk: Optional[int] = Query(None, description="Filtrar cajas por ID de usuario asociado"),
    fecha_creado: Optional[str] = Query(None, description="Filtrar cajas por fecha de creación"),
    fecha_cierre: Optional[str] = Query(None, description="Filtrar cajas por fecha de cierre"),
    limit: int = Query(100, ge=0, description="Cantidad máxima de registros a devolver"),
    offset: int = Query(0, ge=0, description="Offset desde el cual devolver registros, por defecto 0"),
):
    filtros = {}
    if id is not None:
        filtros["id"] = id
    if id_usuariofk is not None:
        filtros["id_usuariofk"] = id_usuariofk
    if fecha_creado is not None:
        filtros["fecha_creado"] = fecha_creado
    if fecha_cierre is not None:
        filtros["fecha_cierre"] = fecha_cierre

    result = await obtener_cajas(filtros=filtros, limite=limit, offset=offset)
    return {"message": result}


@router.get("/{id}", dependencies=[Depends(permiso_requerido('Cajas', 'leer'))], summary="Obtener caja por ID", description="Obtiene una caja específica por su ID, incluyendo egresos, pagos_venta y pagos_cuota asociados.")
async def obtenerCajaPorIdApi(id: int):
    filtros = {"id": id}
    result = await obtener_caja_por_id_con_movimientos(filtros)

    if not result:
        return {"message": f"Caja con ID {id} no encontrada"}
    return {"message": result}

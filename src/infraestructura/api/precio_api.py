from typing import Optional

from fastapi import APIRouter, Depends, Query

from src.infraestructura.adapters.requests.precio_request import (
    PrecioRequest, PrecioUpdateRequest)
from src.infraestructura.api.dependencies import permiso_requerido

from ..services.precio_service import (actualizar_precio, crear_precio,
                                       obtener_precios)

router = APIRouter()

@router.put("/{id}", dependencies=[Depends(permiso_requerido('Precio', 'editar'))], summary="Actualizar precio", description="Actualiza un precio existente por su ID.")
async def actualizarPrecioApi(id: int, requestBody: PrecioUpdateRequest, current_user: dict = Depends(permiso_requerido('Precio', 'editar'))):
    payload = requestBody.model_dump(exclude_unset=True)
    
    # Propagar el actor autenticado antes de persistir
    actor_id = current_user.get("id")
    if actor_id is None:
        raise HTTPException(status_code=401, detail="No se pudo determinar el usuario autenticado.")
    payload["actualizado_por"] = actor_id
    
    result = await actualizar_precio(id, payload)
    return {"message": result}

@router.patch("/{id}", dependencies=[Depends(permiso_requerido('Precio', 'editar'))], summary="Actualizar precio parcialmente", description="Actualiza parcialmente un precio existente por su ID.")
async def patchPrecioApi(id: int, requestBody: PrecioUpdateRequest, current_user: dict = Depends(permiso_requerido('Precio', 'editar'))):
    return await actualizarPrecioApi(id, requestBody, current_user)

@router.post("/", dependencies=[Depends(permiso_requerido('Precio', 'crear'))], summary="Crear precio", description="Crea un nuevo precio.")
async def agregarPrecioApi(requestBody: PrecioRequest, current_user: dict = Depends(permiso_requerido('Precio', 'crear'))):
    payload = requestBody.model_dump()
    
    # Propagar el actor autenticado antes de persistir
    actor_id = current_user.get("id")
    if actor_id is None:
        raise HTTPException(status_code=401, detail="No se pudo determinar el usuario autenticado.")
    payload["actualizado_por"] = actor_id
    
    result = await crear_precio(payload)
    return {"message": result}

@router.get("/", dependencies=[Depends(permiso_requerido('Precios', 'leer'))], summary="Obtener precios", description="Obtiene una lista de precios con filtros opcionales.")
async def obtenerPreciosApi(
    id: Optional[str] = Query(None, description="Filtrar precios por ID"),
    cod_barra: Optional[str] = Query(None, description="Filtrar por código de barras"),
    producto: Optional[str] = Query(None, description="Filtrar por nombre de producto"),
    producto_id: Optional[int] = Query(None, description="Filtrar precios por ID de producto"),
    id_detalleproductofk: Optional[str] = Query(None, description="Filtrar precios por código de detalle de producto"),
    valido_desde: Optional[str] = Query(None, description="Filtrar precios válidos desde una fecha de inicio"),
    valido_hasta: Optional[str] = Query(None, description="Filtrar precios válidos hasta una fecha de fin"),
    limit: int = Query(100, ge=0, description="Cantidad máxima de registros a devolver"),
    offset: int = Query(0, ge=0, description="Offset desde el cual devolver registros, por defecto 0"),
):
    filtros = {}
    if id is not None:
        filtros["id"] = id
    if cod_barra is not None:
        filtros["cod_barra"] = cod_barra
    if producto is not None:
        filtros["producto"] = producto
    if producto_id is not None:
        filtros["producto_id"] = producto_id
    if id_detalleproductofk is not None:
        filtros["detalles_precio.id_detalleproductofk"] = id_detalleproductofk
    if valido_desde is not None:
        filtros["valido_desde"] = valido_desde
    if valido_hasta is not None:
        filtros["valido_hasta"] = valido_hasta

    # Relación indirecta: precios -> detalles_precio -> detalles_producto -> productos.
    # La tabla intermedia que mapea productos es `detalles_producto` (por `detalles_precio.detalles_producto_cod`).
    # Nota: el FK directo en bdd.sql es detalles_precio -> precios, detalles_precio -> productos(vía id_productofk),
    # y detalles_precio -> detalles_producto.
    # Este select intenta traer el producto a través de los datos del detalle.
    result = await obtener_precios(
        filtros=filtros,
        columnas='*, detalles_precio(*, detalles_producto(*, productos(*)))',
        limite=limit,
        offset=offset,
    )
    return {"message": result}

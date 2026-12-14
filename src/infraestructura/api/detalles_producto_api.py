from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query

from src.infraestructura.adapters.requests.detalles_producto_request import (
    DetalleProductoRequest, DetalleProductoUpdateRequest)
from src.infraestructura.api.dependencies import permiso_requerido
from src.infraestructura.services.detalles_producto_service import (
    actualizar_detalles_producto, crear_detalles_producto,
    obtener_detalles_productos)

router = APIRouter()

@router.put("/{cod_barra}", dependencies=[Depends(permiso_requerido('Productos', 'editar'))], summary="Actualizar detalle de producto", description="Actualiza un detalle de producto existente por su código de barra.")
async def actualizarDetalleProductoApi(cod_barra: str, requestBody: DetalleProductoUpdateRequest, current_user: dict = Depends(permiso_requerido('Productos', 'editar'))):
    payload = requestBody.model_dump(exclude_unset=True)
    actor_id = current_user.get("id")
    if actor_id is None:
        raise HTTPException(status_code=401, detail="No se pudo determinar el usuario autenticado.")
    payload["actualizado_por"] = actor_id
    result = await actualizar_detalles_producto(cod_barra, payload)
    return {"message": result}

@router.patch("/{cod_barra}", dependencies=[Depends(permiso_requerido('Productos', 'editar'))], summary="Actualizar detalle de producto parcialmente", description="Actualiza parcialmente un detalle de producto existente por su código de barra.")
async def patchDetalleProductoApi(cod_barra: str, requestBody: DetalleProductoUpdateRequest, current_user: dict = Depends(permiso_requerido('Productos', 'editar'))):
    return await actualizarDetalleProductoApi(cod_barra, requestBody, current_user)

@router.post("/", dependencies=[Depends(permiso_requerido('Productos', 'crear'))], summary="Crear detalle de producto", description="Crea un nuevo detalle de producto.")
async def agregarDetalleProductoApi(requestBody: DetalleProductoRequest, current_user: dict = Depends(permiso_requerido('Productos', 'crear'))):
    payload = requestBody.model_dump()
    actor_id = current_user.get("id")
    if actor_id is None:
        raise HTTPException(status_code=401, detail="No se pudo determinar el usuario autenticado.")
    payload["actualizado_por"] = actor_id
    result = await crear_detalles_producto(payload)
    return {"message": result}

@router.get("/{cod_barra}", dependencies=[Depends(permiso_requerido('Productos', 'leer'))], summary="Obtener detalle de producto por código de barra", description="Obtiene el detalle del producto asociado a un código de barra e incluye producto y precios.")
async def obtenerDetalleProductoPorCodBarraApi(
    cod_barra: str, 
    include: Optional[str] = Query(None, description="Filtro de inclusiones: 'precios' para incluir precios asociados.")
):
    include_values = {value.strip() for value in (include or "").split(",")}
    
    result = await obtener_detalles_productos(
        filtros={"cod_barra": cod_barra},
        include_producto=True,
        include_precios="precios" in include_values,
        filtros_producto=None
    )
    return {"message": result}

@router.get("/", dependencies=[Depends(permiso_requerido('Productos', 'leer'))], summary="Obtener detalles de productos", description="Obtiene una lista de detalles de productos con filtros opcionales.")
async def obtenerDetallesProductosApi(
    q: Optional[str] = Query(None, description="Buscar en cod_barra (siempre) y en nombre de producto (solo si include=producto). Coincidencia por contenido (contiene)."),
    es_comida: Optional[bool] = Query(None, description="Filtrar productos por es_comida=true/false"),
    id: Optional[str] = Query(None, description="Filtrar detalles de productos por ID"),
    color: Optional[str] = Query(None, description="Filtrar detalles de productos por color"),
    tamanho: Optional[int] = Query(None, description="Filtrar detalles de productos por tamaño"),
    cod_barra: Optional[str] = Query(None, description="Filtrar detalles de productos por código de barra"),
    unidad_por_lote: Optional[int] = Query(None, description="Filtrar detalles de productos por unidades por lote"),
    stock_minimo: Optional[int] = Query(None, ge=0, description="Filtrar detalles con stock disponible estrictamente mayor a este valor"),
    include: Optional[str] = Query(None, description="include=producto para incluir datos del producto, include=precios para incluir precios asociados"),
    limit: int = Query(100, ge=0, description="Cantidad máxima de registros a devolver"),
    offset: int = Query(0, ge=0, description="Offset desde el cual devolver registros, por defecto 0"),
):
    filtros = {}
    if id is not None:
        filtros["id"] = id
    if color is not None:
        filtros["color"] = color
    if tamanho is not None:
        filtros["tamanho"] = tamanho
    if cod_barra is not None:
        filtros["cod_barra"] = cod_barra
    if unidad_por_lote is not None:
        filtros["unidad_por_lote"] = unidad_por_lote
    if stock_minimo is not None:
        filtros["stock_minimo"] = stock_minimo
    
    # Nuevo: filtros por producto
    filtros_producto = {}
    if q is not None:
        filtros_producto["q"] = q
    if es_comida is not None:
        filtros_producto["es_comida"] = es_comida
    
    include_values = {value.strip() for value in (include or "").split(",")}
    include_producto = "producto" in include_values
    include_precios = "precios" in include_values
    
    result = await obtener_detalles_productos(
        filtros, 
        include_producto=include_producto,
        include_precios=include_precios,
        filtros_producto=filtros_producto,
        limite=limit,
        offset=offset,
    )

    return {"message": result}

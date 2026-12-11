from datetime import datetime
from typing import Optional

from fastapi import APIRouter, Depends, Query, HTTPException

from src.infraestructura.adapters.requests.detalles_producto_request import (
    DetalleProductoRequest, DetalleProductoUpdateRequest)
from src.infraestructura.api.dependencies import permiso_requerido
from src.infraestructura.services.detalles_producto_service import (
    actualizar_detalles_producto, crear_detalles_producto,
    obtener_detalles_productos)
from src.shared.utils.constants import DIA_MAP_ESPANOL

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
async def obtenerDetalleProductoPorCodBarraApi(cod_barra: str):
    result = await obtener_detalles_productos(
        filtros={"cod_barra": cod_barra},
        include_producto=True,
        include_precios=True,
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
    
    # Determinar qué inclusiones solicitar
    include_producto = include == "producto" or (include and "producto" in include)
    include_precios = include == "precios" or (include and "precios" in include)
    
    result = await obtener_detalles_productos(
        filtros, 
        include_producto=include_producto,
        include_precios=include_precios,
        filtros_producto=filtros_producto,
        limite=limit,
        offset=offset,
    )

    if include_precios and result:
        # Lógica exclusiva para este endpoint: filtrar por día actual y ordenar
        dia_actual = datetime.now().strftime("%A").lower()
        dia_key = DIA_MAP_ESPANOL.get(dia_actual, "lunes")

        for item in result:
            if 'detalles_precio' in item:
                raw_precios = item.pop('detalles_precio')
                # Filtrar solo los que tengan el día actual como True y ordenar por valido_hasta DESC
                item['precios'] = [
                    p.get('id_preciofk') for p in raw_precios 
                    if isinstance(p, dict) and p.get(dia_key) is True
                ]
                # Ordenar la lista resultante (aunque ya viene ordenada por el SQL si lo hubiéramos puesto, 
                # aquí lo hacemos explícitamente sobre los filtrados).
                item['precios'].sort(key=lambda x: x.get('valido_hasta', ''), reverse=True)

    return {"message": result}

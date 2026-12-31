from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query

from src.infraestructura.api.dependencies import permiso_requerido
from src.infraestructura.services.producto_service import ProductoReferenciaInvalida
from src.shell.adapters.database.generic_crud import get as crud_get
from src.infraestructura.adapters.requests.producto_request import (
    ProductoRequest, ProductoUpdateRequest)
from src.shell.flujo.producto.consultarProducto import (
    attach_precios_a_detalles, obtener_producto_con_detalles,
    obtener_productos_con_detalles)

from ..services.producto_service import (actualizar_producto, crear_producto,
                                         obtener_detallesProducto,
                                         obtener_producto, obtener_productos)
from .schemas.relational_sanitizers import ProductoListResponse

router = APIRouter()


@router.put(
    "/{id}",
    summary="Actualizar producto",
    description="Actualiza un producto existente por su ID.",
)
async def actualizarProductoApi(
    id: int,
    requestBody: ProductoUpdateRequest,
    current_user: dict = Depends(permiso_requerido("Productos", "editar")),
):
    payload = requestBody.model_dump(exclude_unset=True)
    
    # Propagar el actor autenticado antes de persistir
    actor_id = current_user.get("id")
    if actor_id is None:
        raise HTTPException(status_code=401, detail="No se pudo determinar el usuario autenticado.")
    payload["actualizado_por"] = actor_id
    
    result = await actualizar_producto(id, payload)
    return {"message": result}


@router.patch(
    "/{id}",
    summary="Actualizar producto parcialmente",
    description="Actualiza parcialmente un producto existente por su ID.",
)
async def patchProductoApi(
    id: int,
    requestBody: ProductoUpdateRequest,
    current_user: dict = Depends(permiso_requerido("Productos", "editar")),
):
    return await actualizarProductoApi(id, requestBody, current_user)


@router.post(
    "/",
    summary="Crear producto",
    description="Crea un nuevo producto.",
)
async def agregarProductoApi(
    requestBody: ProductoRequest,
    current_user: dict = Depends(permiso_requerido("Productos", "crear")),
):
    payload = requestBody.model_dump()
    
    # Propagar el actor autenticado antes de persistir
    actor_id = current_user.get("id")
    if actor_id is None:
        raise HTTPException(status_code=401, detail="No se pudo determinar el usuario autenticado.")
    payload["actualizado_por"] = actor_id
    
    try:
        result = await crear_producto(payload)
    except ProductoReferenciaInvalida as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return {"message": result}


@router.get(
    "/",
    dependencies=[Depends(permiso_requerido("Productos", "leer"))],
    summary="Obtener productos",
    description="Obtiene una lista de productos con filtros opcionales.",
    response_model=ProductoListResponse,
    response_model_exclude_none=True,
)
async def obtenerProductosApi(
    id: Optional[str] = Query(None, description="Filtrar productos por ID"),
    nombre: Optional[str] = Query(None, description="Filtrar productos por nombre parcial"),
    q: Optional[str] = Query(None, description="Búsqueda genérica (ID si es numérico, o nombre parcial)"),
    estado: Optional[int] = Query(
        None, description="Filtrar productos por estado (1 para activo, 0 para inactivo)"
    ),
    id_categoriafk: Optional[int] = Query(None, description="Filtrar productos por ID de categoría"),
    id_marcafk: Optional[int] = Query(None, description="Filtrar productos por ID de marca"),
    pesable: Optional[bool] = Query(None, description="Filtrar productos que son pesables"),
    perecedero: Optional[bool] = Query(None, description="Filtrar productos que son perecederos"),
    include: Optional[str] = Query(
        None, description="Opcional: include=detallesProducto para incluir detalles y sus precios"
    ),
    mostrar_inactivo: Optional[int] = Query(
        None, description="Si es 1, muestra registros inactivos (estado=0). Por defecto solo muestra activos"
    ),
    limit: int = Query(100, ge=0, description="Cantidad máxima de registros a devolver"),
    offset: int = Query(0, ge=0, description="Offset inicial para paginación"),
):
    filtros = {}
    if q is not None:
        if q.isdigit():
            if id is None:
                filtros["id"] = int(q)
        else:
            if nombre is None:
                filtros["nombre"] = q

    if id is not None:
        filtros["id"] = id
    if nombre is not None:
        filtros["nombre"] = nombre
    if estado is not None:
        filtros["estado"] = estado
    if id_categoriafk is not None:
        filtros["id_categoriafk"] = id_categoriafk
    if id_marcafk is not None:
        filtros["id_marcafk"] = id_marcafk
    if pesable is not None:
        filtros["pesable"] = pesable
    if perecedero is not None:
        filtros["perecedero"] = perecedero

    if mostrar_inactivo != 1 and "estado" not in filtros:
        filtros["mostrar_inactivo"] = 0  # estado != 0

    if include == "detallesProducto":
        result = await obtener_productos_con_detalles(
            filtros,
            incluir_precios=True,
            incluir_detalles=True,
            incluir_categoria=True,
        )
    else:
        result = await obtener_productos_con_detalles(
            filtros,
            incluir_precios=False,
            incluir_detalles=False,
            incluir_categoria=True,
        )

    # Aplicar paginación en memoria si el resultado ya está ensamblado en Python
    if isinstance(result, list):
        start = int(offset or 0)
        end = start + int(limit) if limit is not None else None
        result = result[start:end]

    return {"message": result}


@router.get(
    "/{id}",
    dependencies=[Depends(permiso_requerido("Productos", "leer"))],
    summary="Obtener producto",
    description="Obtiene un producto por su ID.",
)
async def obtenerProductoApi(
    id: int,
    include: Optional[str] = Query(
        None, description="Opcional: include=detallesProducto para incluir detalles y sus precios"
    ),
):
    if include == "detallesProducto":
        result = await obtener_producto_con_detalles(id)
    else:
        result = await obtener_productos_con_detalles(
            {"id": id},
            incluir_precios=False,
            incluir_detalles=False,
            incluir_categoria=True,
        )
        if isinstance(result, list):
            result = result[0] if result else None
    return {"message": result}


@router.get(
    "/{id}/detallesProducto",
    dependencies=[Depends(permiso_requerido("Productos", "leer"))],
    summary="Obtener detallesProducto",
    description="Obtiene solo los detallesProducto (detalles_producto) de un producto.",
)
async def obtenerDetallesProductoApi(id: int):
    result = await obtener_detallesProducto(id)
    return {"message": result}


@router.get(
    "/detalles_producto/{id}",
    dependencies=[Depends(permiso_requerido("Productos", "leer"))],
    summary="Obtener detalles_producto por cod_barra (alias)",
    description="Alias: Retorna el detalle_producto por cod_barra, con precios y el producto asociado.",
)
async def obtenerDetalleProductoPorCodBarraApi(id: int):
    detalles = await crud_get(
        "detalles_producto",
        filtros={"cod_barra": id},
        limite=100,
        offset=0,
        columns="*",
    )
    if not detalles:
        return {"message": None}

    detalle = detalles[0] if isinstance(detalles, list) else detalles
    detalle_list = [detalle] if not isinstance(detalle, list) else detalle

    detalle_con_precios = await attach_precios_a_detalles(detalle_list)
    detalle_con_precios_obj = detalle_con_precios[0] if detalle_con_precios else detalle

    id_producto = detalle_con_precios_obj.get("id_productofk") if isinstance(detalle_con_precios_obj, dict) else None
    producto_asociado = None
    if id_producto is not None:
        # producto con marca (sin detalles)
        producto_asociado = await obtener_producto(id_producto)

    return {"message": {"detalle": detalle_con_precios_obj, "producto": producto_asociado}}

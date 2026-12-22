from typing import Optional

from fastapi import APIRouter, Depends, Query

from src.infraestructura.adapters.requests.cliente_request import (
    ClienteRequest, ClienteUpdateRequest)
from src.infraestructura.api.dependencies import permiso_requerido

from ..services.cliente_service import (actualizar_cliente, crear_cliente,
                                        obtener_clientes)

router = APIRouter()


@router.put("/{id}", dependencies=[Depends(permiso_requerido('Clientes', 'editar'))], summary="Actualizar cliente", description="Actualiza un cliente existente por su ID.")
async def actualizarClienteApi(id: int, requestBody: ClienteUpdateRequest, current_user: dict = Depends(permiso_requerido('Clientes', 'editar'))):
    payload = requestBody.model_dump(exclude_unset=True)
    actor_id = current_user.get("id")
    if actor_id is None:
        raise HTTPException(status_code=401, detail="No se pudo determinar el usuario autenticado.")
    payload["actualizado_por"] = actor_id
    result = await actualizar_cliente(id, payload)
    return {"message": result}


@router.patch("/{id}", dependencies=[Depends(permiso_requerido('Clientes', 'editar'))], summary="Actualizar cliente parcialmente", description="Actualiza parcialmente un cliente existente por su ID.")
async def patchClienteApi(id: int, requestBody: ClienteUpdateRequest, current_user: dict = Depends(permiso_requerido('Clientes', 'editar'))):
    return await actualizarClienteApi(id, requestBody, current_user)


@router.post("/", dependencies=[Depends(permiso_requerido('Clientes', 'crear'))], summary="Crear cliente", description="Crea un nuevo cliente.")
async def agregarClienteApi(requestBody: ClienteRequest, current_user: dict = Depends(permiso_requerido('Clientes', 'crear'))):
    payload = requestBody.model_dump()
    actor_id = current_user.get("id")
    if actor_id is None:
        raise HTTPException(status_code=401, detail="No se pudo determinar el usuario autenticado.")
    payload["actualizado_por"] = actor_id
    result = await crear_cliente(payload)
    return {"message": result}


@router.get("/", dependencies=[Depends(permiso_requerido('Clientes', 'leer'))], summary="Obtener clientes", description="Obtiene una lista de clientes con filtros opcionales.")
async def obtenerClientesApi(
    q: Optional[str] = Query(None, description="Buscar por nombre completo de la persona asociada (nombre, apellido o cedula, contiene)"),
    id: Optional[str] = Query(None, description="Filtrar clientes por ID"),
    ruc: Optional[int] = Query(None, description="Filtrar clientes por RUC"),
    razon_social: Optional[str] = Query(None, description="Filtrar clientes por razón social parcial"),
    persona_fisica: Optional[int] = Query(None, description="Filtrar clientes por tipo de persona física"),
    id_personafk: Optional[int] = Query(None, description="Filtrar clientes por ID de persona asociada"),
    estado: Optional[int] = Query(None, description="Filtrar clientes por estado (1 para activo, 0 para inactivo)"),
    mostrar_inactivo: Optional[int] = Query(None, description="Si es 1, muestra registros inactivos (estado=0). Por defecto solo muestra activos"),
    limit: int = Query(100, ge=0, description="Cantidad máxima de registros a devolver"),
    offset: int = Query(0, ge=0, description="Offset desde el cual devolver registros, por defecto 0"),
):
    filtros = {}
    if q is not None:
        if q.isnumeric():
            filtros["__filtro_compuesto"] = (
                "personas.cedula LIKE ?",
                (f"%{q}%",),
            )
        else:
            q = q.replace(" ", "%")
            filtros["__filtro_compuesto"] = (
                "personas.nombres LIKE ? OR personas.apellidos LIKE ?",
                (f"%{q}%", f"%{q}%"),
            )
    if id is not None:
        filtros["id"] = id
    if ruc is not None:
        filtros["ruc"] = ruc
    if razon_social is not None:
        filtros["razon_social"] = razon_social
    if persona_fisica is not None:
        filtros["persona_fisica"] = persona_fisica
    if id_personafk is not None:
        filtros["id_personafk"] = id_personafk
    if estado is not None:
        filtros["estado"] = estado

    result = await obtener_clientes(filtros=filtros, columnas='*', limite=limit, offset=offset)
    return {"message": result}

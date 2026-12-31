from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query

from src.infraestructura.adapters.requests.rol_request import (
    RolRequest, RolUpdateRequest)
from src.infraestructura.api.dependencies import permiso_requerido

from ..services.rol_service import (actualizar_rol, crear_rol,
                                    obtener_rol_por_id, obtener_roles)
from .schemas.relational_sanitizers import RolListResponse, RolSingleResponse

router = APIRouter()


@router.put(
    "/{id}",
    dependencies=[Depends(permiso_requerido('Roles', "editar"))],
    summary="Actualizar rol",
    description="Actualiza un rol existente por su ID.",
)
async def actualizarRolApi(id: int, requestBody: RolUpdateRequest, current_user: dict = Depends(permiso_requerido('Roles', 'editar'))):
    payload = requestBody.model_dump(exclude_unset=True)
    
    # Propagar el actor autenticado antes de persistir
    actor_id = current_user.get("id")
    if actor_id is None:
        raise HTTPException(status_code=401, detail="No se pudo determinar el usuario autenticado.")
    payload["actualizado_por"] = actor_id
    
    result = await actualizar_rol(id, payload)
    return {"message": result}


@router.patch(
    "/{id}",
    dependencies=[Depends(permiso_requerido('Roles', "editar"))],
    summary="Actualizar rol parcialmente",
    description="Actualiza parcialmente un rol existente por su ID.",
)
async def patchRolApi(id: int, requestBody: RolUpdateRequest, current_user: dict = Depends(permiso_requerido('Roles', 'editar'))):
    return await actualizarRolApi(id, requestBody, current_user)


@router.post(
    "/",
    dependencies=[Depends(permiso_requerido('Roles', "crear"))],
    summary="Crear rol",
    description="Crea un nuevo rol.",
)
async def agregarRolApi(requestBody: RolRequest, current_user: dict = Depends(permiso_requerido('Roles', 'crear'))):
    payload = requestBody.model_dump()
    
    # Propagar el actor autenticado antes de persistir
    actor_id = current_user.get("id")
    if actor_id is None:
        raise HTTPException(status_code=401, detail="No se pudo determinar el usuario autenticado.")
    payload["actualizado_por"] = actor_id
    
    result = await crear_rol(payload)
    return {"message": result}


@router.get(
    "/",
    dependencies=[Depends(permiso_requerido('Roles', "leer"))],
    summary="Obtener roles",
    description="Obtiene una lista de roles con filtros opcionales.",
    response_model=RolListResponse,
)
async def obtenerRolesApi(
    id: Optional[str] = Query(None, description="Filtrar roles por ID"),
    q: Optional[str] = Query(None, description="Buscar por nombre u observacion"),
    nombre: Optional[str] = Query(None, description="Filtrar roles por nombre parcial"),
    observacion: Optional[str] = Query(None, description="Filtrar roles por observacion parcial"),
    estado: Optional[int] = Query(None, description="Filtrar roles por estado (1 activo, 0 inactivo)"),
    mostrar_inactivo: Optional[int] = Query(
        None, description="Si es 1, muestra registros inactivos (estado=0). Por defecto solo muestra activos"
    ),
):
    filtros = {}
    if id is not None:
        filtros["id"] = id
    if q is not None:
        q = q.replace(" ", "%")
        filtros["__filtro_compuesto"] = (
            "roles.nombre LIKE ? OR roles.observacion LIKE ?",
            (f"%{q}%", f"%{q}%"),
        )
    if nombre is not None:
        filtros["nombre"] = nombre
    if observacion is not None:
        filtros["observacion"] = observacion
    if estado is not None:
        filtros["estado"] = estado
    # Por defecto ocultar inactivos (estado=0), mostrar solo activos
    if mostrar_inactivo != 1:
        filtros["estado"] = 1

    result = await obtener_roles(filtros)
    return {"message": result}


@router.get(
    "/{id_rol}",
    dependencies=[Depends(permiso_requerido('Roles', "leer"))],
    summary="Obtener rol por ID",
    description="Obtiene la información de un rol junto con sus permisos activos (permiso.estado == 1).",
    response_model=RolSingleResponse,
)
async def obtenerRolPorIdApi(id_rol: int):
    result = await obtener_rol_por_id(id_rol)
    if result is None:
        raise HTTPException(status_code=404, detail=f"Rol con id {id_rol} no encontrado")
    return {"message": result}

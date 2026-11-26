from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query

from src.infraestructura.adapters.requests.permiso_rol_request import (
    PermisoRolRequest, PermisoRolUpdateRequest)
from src.infraestructura.api.dependencies import permiso_requerido

from ..repositories.permiso_rol_repository import (actualizarPermisoRol,
                                                   obtenerPermisoRol,
                                                   obtenerPermisosPorRol,
                                                   obtenerRolesPorPermiso)

router = APIRouter()

@router.put("/{id}", dependencies=[Depends(permiso_requerido('Permisos_rol', 'editar'))], summary="Actualizar asignación de permiso a rol", description="Actualiza los niveles de acceso de un permiso en un rol.")
async def actualizarPermisoRolApi(id: int, requestBody: PermisoRolUpdateRequest, current_user: dict = Depends(permiso_requerido('Permisos_rol', 'editar'))):
    payload = requestBody.model_dump(exclude_unset=True)
    
    # Propagar el actor autenticado antes de persistir
    actor_id = current_user.get("id")
    if actor_id is None:
        raise HTTPException(status_code=401, detail="No se pudo determinar el usuario autenticado.")
    payload["actualizado_por"] = actor_id
    
    result = await actualizarPermisoRol(payload, id)
    return {"message": result}

@router.patch("/{id}", dependencies=[Depends(permiso_requerido('Permisos_rol', 'editar'))], summary="Actualizar asignación parcialmente", description="Actualiza parcialmente los niveles de acceso.")
async def patchPermisoRolApi(id: int, requestBody: PermisoRolUpdateRequest, current_user: dict = Depends(permiso_requerido('Permisos_rol', 'editar'))):
    return await actualizarPermisoRolApi(id, requestBody, current_user)

@router.post("/", dependencies=[Depends(permiso_requerido('Permisos_rol', 'crear'))], summary="Asignar permiso a rol", description="Asigna un permiso a un rol con niveles específicos de acceso.")
async def agregarPermisoRolApi(requestBody: PermisoRolRequest, current_user: dict = Depends(permiso_requerido('Permisos_rol', 'crear'))):
    payload = requestBody.model_dump()
    
    # Propagar el actor autenticado antes de persistir
    actor_id = current_user.get("id")
    if actor_id is None:
        raise HTTPException(status_code=401, detail="No se pudo determinar el usuario autenticado.")
    payload["actualizado_por"] = actor_id
    
    result = await actualizarPermisoRol(payload)
    return {"message": result}

@router.get("/", summary="Obtener asignaciones de permisos a roles", description="Obtiene una lista de asignaciones con filtros opcionales.")
async def obtenerPermisosRolesApi(
    id: Optional[int] = Query(None, description="Filtrar por ID de asignación"),
    id_permisofk: Optional[int] = Query(None, description="Filtrar por permiso"),
    id_rolfk: Optional[int] = Query(None, description="Filtrar por rol"),
    crear: Optional[bool] = Query(None, description="Filtrar por permiso de crear"),
    editar: Optional[bool] = Query(None, description="Filtrar por permiso de editar"),
    eliminar: Optional[bool] = Query(None, description="Filtrar por permiso de eliminar"),
    leer: Optional[bool] = Query(None, description="Filtrar por permiso de lectura"),
    limit: int = Query(100, ge=0, description="Cantidad máxima de registros a devolver"),
    offset: int = Query(0, ge=0, description="Offset desde el cual devolver registros, por defecto 0"),
):
    filtros = {}
    if id is not None:
        filtros["id"] = id
    if id_permisofk is not None:
        filtros["id_permisofk"] = id_permisofk
    if id_rolfk is not None:
        filtros["id_rolfk"] = id_rolfk
    if crear is not None:
        filtros["crear"] = crear
    if editar is not None:
        filtros["editar"] = editar
    if eliminar is not None:
        filtros["eliminar"] = eliminar
    if leer is not None:
        filtros["leer"] = leer

    result = await obtenerPermisoRol(filtros=filtros, columnas='*', limite=limit, offset=offset)
    return {"message": result}

@router.get("/rol/{id_rol}", dependencies=[Depends(permiso_requerido('Permisos_rol', 'leer'))], summary="Obtener permisos de un rol", description="Obtiene todos los permisos asignados a un rol específico.")
async def obtenerPermisosDeRolApi(id_rol: int):
    result = await obtenerPermisosPorRol(id_rol)
    return {"message": result}

@router.get("/permiso/{id_permiso}", dependencies=[Depends(permiso_requerido('Permisos_rol', 'leer'))], summary="Obtener roles con un permiso", description="Obtiene todos los roles que tienen asignado un permiso específico.")
async def obtenerRolesConPermisoApi(id_permiso: int):
    result = await obtenerRolesPorPermiso(id_permiso)
    return {"message": result}

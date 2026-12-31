from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query

from src.domain.entities.permiso import Permiso
from src.infraestructura.adapters.requests.permiso_request import (
    PermisoRequest, PermisoUpdateRequest)
from src.infraestructura.api.dependencies import permiso_requerido

from ..repositories.permiso_repository import PermisoRepositoryImpl
from ..repositories.permiso_rol_repository import (actualizarPermisoRol,
                                                   obtenerPermisoRol)
from ..repositories.rol_repository import obtenerRol

router = APIRouter()


@router.put("/{id}", dependencies=[Depends(permiso_requerido('Permisos', 'editar'))], summary="Actualizar permiso", description="Actualiza un permiso existente por su ID.")
async def actualizarPermisoApi(id: int, requestBody: PermisoUpdateRequest, current_user: dict = Depends(permiso_requerido('Permisos', 'editar'))):
    payload = requestBody.model_dump(exclude_unset=True)
    
    # Propagar el actor autenticado antes de persistir
    actor_id = current_user.get("id")
    if actor_id is None:
        raise HTTPException(status_code=401, detail="No se pudo determinar el usuario autenticado.")
    payload["actualizado_por"] = actor_id
    
    repo = PermisoRepositoryImpl()
    result = await repo.actualizar(id, payload)
    return {"message": result}


@router.patch("/{id}", dependencies=[Depends(permiso_requerido('Permisos', 'editar'))], summary="Actualizar permiso parcialmente", description="Actualiza parcialmente un permiso existente por su ID.")
async def patchPermisoApi(id: int, requestBody: PermisoUpdateRequest, current_user: dict = Depends(permiso_requerido('Permisos', 'editar'))):
    return await actualizarPermisoApi(id, requestBody, current_user)


@router.post("/", dependencies=[Depends(permiso_requerido('Permisos', 'crear'))], summary="Crear permiso", description="Crea un nuevo permiso.")
async def agregarPermisoApi(requestBody: PermisoRequest, current_user: dict = Depends(permiso_requerido('Permisos', 'crear'))):
    payload = requestBody.model_dump()
    
    # Propagar el actor autenticado antes de persistir
    actor_id = current_user.get("id")
    if actor_id is None:
        raise HTTPException(status_code=401, detail="No se pudo determinar el usuario autenticado.")
    payload["actualizado_por"] = actor_id
    
    repo = PermisoRepositoryImpl()
    permiso = Permiso(
        id=None,
        nombre=payload.get("nombre"),
        estado=payload.get("estado", 1),
    )
    result = await repo.guardar(permiso)
    return {"message": result}


@router.get("/", dependencies=[Depends(permiso_requerido('Permisos', 'leer'))], summary="Obtener permisos", description="Obtiene una lista de permisos con filtros opcionales.")
async def obtenerPermisosApi(
    id: Optional[int] = Query(None, description="Filtrar permisos por ID"),
    nombre: Optional[str] = Query(None, description="Filtrar permisos por nombre"),
    limit: int = Query(100, ge=0, description="Cantidad máxima de registros a devolver"),
    offset: int = Query(0, ge=0, description="Offset desde el cual devolver registros, por defecto 0"),
):
    filtros = {}
    if id is not None:
        filtros["id"] = id
    if nombre is not None:
        filtros["nombre"] = nombre

    repo = PermisoRepositoryImpl()
    permisos = await repo.obtener_por_filtros(
        filtros=filtros,
        limite=limit,
        offset=offset,
    )
    result = [
        {"id": permiso.id, "nombre": permiso.nombre, "estado": permiso.estado}
        for permiso in permisos
    ]
    return {"message": result}


@router.get("/asignar_roles/{id_permiso}", summary="Asignar permiso a todos los roles", description="Crea los registros de permiso-rol necesarios para que un permiso quede asociado a todos los roles activos existentes.")
async def asignarPermisoARolesApi(id_permiso: int):
    repo = PermisoRepositoryImpl()
    permisos = await repo.obtener_por_filtros(filtros={"id": id_permiso})
    if not permisos:
        raise HTTPException(status_code=404, detail=f"No existe un permiso con id {id_permiso}")

    roles = await obtenerRol(filtros={"estado": 1})
    asignaciones = await obtenerPermisoRol(filtros={"id_permisofk": id_permiso})
    asignados = {item.get("id_rolfk") for item in asignaciones}
    creados = []
    for rol in roles:
        id_rol = rol.get("id")
        if id_rol is None or id_rol in asignados:
            continue
        creado = await actualizarPermisoRol({
            "id_permisofk": id_permiso,
            "id_rolfk": id_rol,
            "crear": False,
            "editar": False,
            "eliminar": False,
            "leer": False,
        })
        creados.append(creado)
        asignados.add(id_rol)

    result = {
        "id_permiso": id_permiso,
        "registros_creados": creados,
        "total_roles": len(roles),
        "total_creados": len(creados),
    }
    return {"message": result}

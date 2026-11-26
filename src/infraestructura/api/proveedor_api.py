from typing import Optional

from fastapi import APIRouter, Depends, Query

from src.infraestructura.adapters.requests.proveedor_request import (
    ProveedorRequest, ProveedorUpdateRequest)
from src.infraestructura.api.dependencies import permiso_requerido

from ..services.proveedor_service import (actualizar_proveedor,
                                          crear_proveedor, obtener_proveedores)

router = APIRouter()


@router.put("/{id}", dependencies=[Depends(permiso_requerido('Proveedores', 'editar'))], summary="Actualizar proveedor", description="Actualiza un proveedor existente por su ID.")
async def actualizarProveedorApi(id: int, requestBody: ProveedorUpdateRequest, current_user: dict = Depends(permiso_requerido('Proveedores', 'editar'))):
    payload = requestBody.model_dump(exclude_unset=True)
    
    # Propagar el actor autenticado antes de persistir
    actor_id = current_user.get("id")
    if actor_id is None:
        raise HTTPException(status_code=401, detail="No se pudo determinar el usuario autenticado.")
    payload["actualizado_por"] = actor_id
    
    result = await actualizar_proveedor(id, payload)
    return {"message": result}


@router.patch("/{id}", dependencies=[Depends(permiso_requerido('Proveedores', 'editar'))], summary="Actualizar proveedor parcialmente", description="Actualiza parcialmente un proveedor existente por su ID.")
async def patchProveedorApi(id: int, requestBody: ProveedorUpdateRequest, current_user: dict = Depends(permiso_requerido('Proveedores', 'editar'))):
    return await actualizarProveedorApi(id, requestBody, current_user)


@router.post("/", dependencies=[Depends(permiso_requerido('Proveedores', 'crear'))], summary="Crear proveedor", description="Crea un nuevo proveedor.")
async def agregarProveedorApi(requestBody: ProveedorRequest, current_user: dict = Depends(permiso_requerido('Proveedores', 'crear'))):
    payload = requestBody.model_dump()
    
    # Propagar el actor autenticado antes de persistir
    actor_id = current_user.get("id")
    if actor_id is None:
        raise HTTPException(status_code=401, detail="No se pudo determinar el usuario autenticado.")
    payload["actualizado_por"] = actor_id
    
    result = await crear_proveedor(payload)
    return {"message": result}


@router.get("/", dependencies=[Depends(permiso_requerido('Proveedores', 'leer'))], summary="Obtener proveedores", description="Obtiene una lista de proveedores con filtros opcionales.")
async def obtenerProveedoresApi(
    q: Optional[str] = Query(None, description="Buscar por nombre completo de la persona asociada (nombre, apellido o cedula, contiene)"),
    id: Optional[str] = Query(None, description="Filtrar proveedores por ID"),
    razon_social: Optional[str] = Query(None, description="Filtrar proveedores por razón social parcial"),
    ruc: Optional[int] = Query(None, description="Filtrar proveedores por RUC"),
    estado: Optional[int] = Query(None, description="Filtrar proveedores por estado (1 activo, 0 inactivo)"),
    correo: Optional[str] = Query(None, description="Filtrar proveedores por correo"),
    id_personafk: Optional[int] = Query(None, description="Filtrar proveedores por ID de persona asociada"),
    mostrar_inactivo: Optional[int] = Query(None, description="Si es 1, muestra registros inactivos (estado=0). Por defecto solo muestra activos"),
    limit: int = Query(100, ge=0, description="Cantidad máxima de registros a devolver"),
    offset: int = Query(0, ge=0, description="Offset desde el cual devolver registros, por defecto 0"),
):
    filtros = {}
    if q is not None:
        if q.isnumeric():
            # Si es numérico, buscamos en cedula, id_personafk e id usando LIKE para permitir coincidencias parciales
            filtros["__filtro_compuesto"] = f"personas.cedula LIKE '%{q}%' OR proveedores.id_personafk LIKE '%{q}%' OR proveedores.id LIKE '%{q}%'"
        else:
            q = q.replace(" ", "%")
            # Si es texto, buscamos en nombres, apellidos y razón social usando LIKE
            filtros["__filtro_compuesto"] = f"personas.nombres LIKE '%{q}%' OR personas.apellidos LIKE '%{q}%' OR proveedores.razon_social LIKE '%{q}%'"
    if id is not None:
        filtros["id"] = id
    if razon_social is not None:
        filtros["razon_social"] = razon_social
    if ruc is not None:
        filtros["ruc"] = ruc
    if estado is not None:
        filtros["estado"] = estado
    if correo is not None:
        filtros["correo"] = correo
    if id_personafk is not None:
        filtros["id_personafk"] = id_personafk
    if mostrar_inactivo != 1 and "estado" not in filtros:
        filtros["mostrar_inactivo"] = 0  # estado != 0

    result = await obtener_proveedores(filtros=filtros, columnas='*', limite=limit, offset=offset)

    # Si se filtra por id, devolvemos un array con el único proveedor (misma forma que /proveedor con id).
    if id is not None:
        if not result:
            return {"message": f"Proveedor con ID {id} no encontrado"}
        return {"message": result if isinstance(result, list) else [result]}

    return {"message": result}

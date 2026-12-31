from typing import Annotated, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, Request
from pydantic import BaseModel, ConfigDict, StrictInt, StrictStr

from src.configs.empresas import obtener_empresa_habilitada
from src.infraestructura.adapters.requests.usuario_request import (
    UsuarioRequest, UsuarioUpdateRequest)
from src.infraestructura.api.dependencies import permiso_requerido
from src.infraestructura.config.tenant_context import (
    establecer_empresa_actual, restaurar_empresa_actual)
from src.infraestructura.repositories.refresh_token_repository import \
    TursoRefreshTokenRepository
from src.shared.security.auth_handler import (crear_token_acceso,
                                              decodificar_token,
                                              hash_refresh_token)
from src.shared.security.password_hasher import hash_password
from src.shell.adapters.database.generic_crud import count
from src.shell.flujo.usuario.procesarLogin import procesarLogin

from ..models.usuario import Usuario
from ..repositories.usuario_repository import (actualizarUsuario,
                                               obtenerUsuarios)
from .schemas.relational_sanitizers import UsuarioListResponse

obtener_usuarios = obtenerUsuarios

router = APIRouter()

# Define un modelo Pydantic para el cuerpo de la solicitud de inicio de sesión
class UsuarioLoginRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    alias: StrictStr
    contra: StrictStr
    id_empresa: StrictInt | StrictStr

@router.post("/login", summary="Iniciar sesión", description="Procesa el inicio de sesión de un usuario con alias y contraseña.")
async def login(request_body: UsuarioLoginRequest, request: Request):
    try:
        empresa = obtener_empresa_habilitada(request_body.id_empresa)
    except (OSError, ValueError) as exc:
        raise HTTPException(
            status_code=500,
            detail="No se pudo cargar la configuración de empresas.",
        ) from exc
    if empresa is None:
        raise HTTPException(
            status_code=401,
            detail="Empresa inválida o deshabilitada.",
        )

    tenant_token = establecer_empresa_actual(empresa.id)
    try:
        user_for_processing = Usuario(
            alias=request_body.alias,
            contra=request_body.contra,
        )
        result = await procesarLogin(
            user_for_processing,
            request,
            id_empresa=empresa.id,
        )
    finally:
        restaurar_empresa_actual(tenant_token)
    
    if not result:
        raise HTTPException(status_code=401, detail="Credenciales inválidas")

    user_data = result[0]
    return {
        "access_token": user_data.get("access_token"),
        "refresh_token": user_data.get("refresh_token"),
        "token_type": "bearer",
        "user": user_data
    }

@router.post("/refresh", summary="Refrescar token", description="Intercambia un refresh token por un nuevo access token.")
async def refresh_token(refresh_token: str):
    claims = decodificar_token(refresh_token)
    id_empresa = claims.get("id_empresa")
    user_id = claims.get("sub")
    if (
        claims.get("token_type") != "refresh"
        or not id_empresa
        or not user_id
        or not claims.get("jti")
    ):
        raise HTTPException(status_code=401, detail="Refresh token inválido.")

    try:
        empresa = obtener_empresa_habilitada(id_empresa)
    except (OSError, ValueError) as exc:
        raise HTTPException(
            status_code=500,
            detail="No se pudo cargar la configuración de empresas.",
        ) from exc
    if empresa is None:
        raise HTTPException(status_code=401, detail="Refresh token inválido.")

    tenant_token = establecer_empresa_actual(empresa.id)
    try:
        repo = TursoRefreshTokenRepository()
        saved_token = await repo.find_by_hash(hash_refresh_token(refresh_token))
    finally:
        restaurar_empresa_actual(tenant_token)

    if not saved_token or str(saved_token.get("user_id")) != str(user_id):
        raise HTTPException(status_code=401, detail="Refresh token inválido.")

    new_access = crear_token_acceso(
        data={
            "sub": str(user_id),
            "id_empresa": empresa.id,
            "alias": claims.get("alias", ""),
        }
    )
    return {
        "access_token": new_access,
        "refresh_token": refresh_token,
        "token_type": "bearer",
    }


@router.put("/{id}", dependencies=[Depends(permiso_requerido('Usuarios', 'editar'))], summary="Actualizar usuario", description="Actualiza un usuario existente por su ID.")
async def actualizarUsuarioApi(id: int, requestBody: UsuarioUpdateRequest, current_user: dict = Depends(permiso_requerido('Usuarios', 'editar'))):
    payload = requestBody.model_dump(exclude_unset=True)
    
    # Propagar el actor autenticado antes de persistir
    actor_id = current_user.get("id")
    if actor_id is None:
        raise HTTPException(status_code=401, detail="No se pudo determinar el usuario autenticado.")
    payload["actualizado_por"] = actor_id
    
    result = await actualizarUsuario(payload, id)
    return {"message": result}


@router.patch("/{id}", dependencies=[Depends(permiso_requerido('Usuarios', 'editar'))], summary="Actualizar usuario parcialmente", description="Actualiza parcialmente un usuario existente por su ID.")
async def patchUsuarioApi(id: int, requestBody: UsuarioUpdateRequest, current_user: dict = Depends(permiso_requerido('usuarios', 'editar'))):
    return await actualizarUsuarioApi(id, requestBody, current_user)


@router.post("/", dependencies=[Depends(permiso_requerido('Usuarios', 'crear'))], summary="Crear usuario", description="Crea un nuevo usuario.")
async def agregarUsuarioApi(requestBody: UsuarioRequest, current_user: dict = Depends(permiso_requerido('Usuarios', 'crear'))):
    payload = requestBody.model_dump()
    
    # Propagar el actor autenticado antes de persistir
    actor_id = current_user.get("id")
    if actor_id is None:
        raise HTTPException(status_code=401, detail="No se pudo determinar el usuario autenticado.")
    payload["actualizado_por"] = actor_id
    
    try:
        payload["contra"] = hash_password(payload["contra"])
        usuario = Usuario(
            id=None,
            alias=payload.get("alias"),
            contra=payload.get("contra"),
            estado=payload.get("estado", 1),
            id_rol=payload.get("id_rolfk"),
            id_persona=payload.get("id_personafk"),
            actualizado_por=payload.get("actualizado_por"),
        )
        result = await actualizarUsuario(usuario)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return {"message": result}


@router.get(
    "/",
    dependencies=[Depends(permiso_requerido('Usuarios', 'leer'))],
    summary="Obtener usuarios",
    description="Obtiene una lista de usuarios con filtros opcionales.",
    response_model=UsuarioListResponse,
)
async def obtenerUsuariosApi(
    q: Annotated[Optional[str], Query(description="Buscar por ID, cédula, nombres o apellidos (coincidencia parcial)")] = None,
    nombre_completo: Annotated[Optional[str], Query(description="Buscar por nombre completo de la persona asociada (nombre o apellido, contiene)")] = None,
    id: Optional[str] = None,
    alias: Optional[str] = None,
    estado: Optional[int] = None,
    id_personafk: Optional[int] = None,
    mostrar_inactivo: Optional[int] = Query(None, description="Si es 1, muestra registros inactivos (estado=0). Por defecto solo muestra activos"),
    limit: int = Query(100, ge=0, description="Cantidad máxima de registros a devolver"),
    offset: int = Query(0, ge=0, description="Offset inicial para paginación"),
):
    filtros = {}
    if q is None:
        q = nombre_completo
    if q is not None:
        if q.isnumeric():
            filtros["__filtro_compuesto"] = (
                "usuarios.id LIKE ? OR personas.cedula LIKE ?",
                (f"%{q}%", f"%{q}%"),
            )
        else:
            q = q.replace(" ", "%")
            filtros["__filtro_compuesto"] = (
                "personas.nombres LIKE ? OR personas.apellidos LIKE ?",
                (f"%{q}%", f"%{q}%"),
            )
    if id is not None:
        filtros["id"] = id
    if alias is not None:
        filtros["alias"] = alias
    if estado is not None:
        filtros["estado"] = estado
    if id_personafk is not None:
        filtros["id_personafk"] = id_personafk
    # Por defecto ocultar inactivos (estado=0), mostrar solo activos
    if mostrar_inactivo != 1:
        filtros["estado"] = 1

    result = await obtener_usuarios(filtros, limite=limit, offset=offset, columnas='*')
    return {"message": result}


@router.post("/usuario_test", dependencies=[Depends(permiso_requerido('usuarios', 'crear'))], summary="Crear usuarios de prueba", description="Crea 5 usuarios de prueba (alias y contra iguales, contra hasheada) solo si NO existe ningún usuario en la base de datos.")
async def usuarioTest():
    # Si existe al menos un usuario en la BD, no creamos nada
    total_usuarios = await count("usuarios")
    if total_usuarios and total_usuarios > 0:
        return {
            "message": "No se crearon usuarios: ya existen usuarios en la base de datos",
            "total_usuarios_existentes": total_usuarios,
            "creados": [],
        }

    usuarios_test = [
        {"id": 1, "contra": "admin", "alias": "admin", "estado": 1, "id_rolfk": 1, "id_personafk": 1000001},
        {"id": 2, "contra": "ana_caja", "alias": "ana_caja", "estado": 1, "id_rolfk": 2, "id_personafk": 1000002},
        {"id": 3, "contra": "luis_caja2", "alias": "luis_caja2", "estado": 1, "id_rolfk": 2, "id_personafk": 1000003},
        {"id": 4, "contra": "marta_mozo", "alias": "marta_mozo", "estado": 1, "id_rolfk": 3, "id_personafk": 1000004},
        {"id": 5, "contra": "diego_mozo", "alias": "diego_mozo", "estado": 1, "id_rolfk": 3, "id_personafk": 1000005},
    ]

    creados = []
    for payload in usuarios_test:
        payload["contra"] = hash_password(payload["contra"])
        usuario = Usuario(
            id=None,
            alias=payload.get("alias"),
            contra=payload.get("contra"),
            estado=payload.get("estado", 1),
            id_rol=payload.get("id_rolfk"),
            id_persona=payload.get("id_personafk"),
            actualizado_por=payload.get("actualizado_por"),
        )
        result = await actualizarUsuario(usuario)
        creados.append(result)

    return {
        "message": "Usuarios de prueba creados",
        "creados": creados,
        "total_usuarios_creados": len(creados),
    }

import re
from collections.abc import AsyncIterator

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from src.configs.empresas import obtener_empresa_habilitada
from src.infraestructura.config.tenant_context import (
    establecer_empresa_actual, restaurar_empresa_actual)
from src.infraestructura.repositories.permiso_repository import \
    PermisoRepositoryImpl
from src.infraestructura.repositories.usuario_repository import obtenerUsuarios
from src.infraestructura.services.rol_service import obtener_roles
from src.shared.security.auth_handler import decodificar_token


def _permission_variants(value: str) -> set[str]:
    text = re.sub(r"[^a-z0-9]+", "", str(value or "").lower())
    variants = {text}
    for suffix in ("es", "s"):
        if text.endswith(suffix) and len(text) > len(suffix):
            variants.add(text[: -len(suffix)])
    return variants


security = HTTPBearer()
permiso_repository = PermisoRepositoryImpl()


async def get_current_user(
    auth: HTTPAuthorizationCredentials = Depends(security),
) -> AsyncIterator[dict]:
    payload = decodificar_token(auth.credentials)
    user_id = payload.get("sub")
    id_empresa = payload.get("id_empresa")
    if (
        payload.get("token_type") != "access"
        or not user_id
        or id_empresa is None
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="El token no contiene una sesión de empresa válida.",
        )

    try:
        empresa = obtener_empresa_habilitada(id_empresa)
    except (OSError, ValueError) as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="No se pudo validar la empresa de la sesión.",
        ) from exc
    if empresa is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="La empresa de la sesión no está habilitada.",
        )

    tenant_token = establecer_empresa_actual(empresa.id)
    try:
        usuarios = await obtenerUsuarios({"id": user_id})
        if not usuarios:
            raise HTTPException(status_code=404, detail="Usuario no encontrado")

        usuario = usuarios[0]

        if usuario.get("estado") != 1:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Usuario inactivo. Contacte al administrador.",
            )

        id_rol = usuario.get("id_rolfk")
        roles = await obtener_roles({"id": id_rol}) if id_rol else []
        if not roles or roles[0].get("estado") != 1:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Rol inactivo o no asignado. Contacte al administrador.",
            )

        usuario["rol"] = roles[0]
        usuario["permisos"] = roles[0].get("permisos", [])
        usuario["id_empresa"] = empresa.id
        yield usuario
    finally:
        restaurar_empresa_actual(tenant_token)


def permiso_requerido(modulo: str, accion: str):
    async def controlador_permisos(current_user: dict = Depends(get_current_user)):
        id_rol = current_user.get('id_rolfk') or current_user.get('rol', {}).get('id')
        permisos = current_user.get('permisos', [])
        modulo_variants = _permission_variants(modulo)
        tiene_permiso_legacy = any(
            _permission_variants((p.get('permisos') or p).get('nombre')) & modulo_variants
            and (
                p.get(accion) is True
                or p.get(accion) == 1
                or p.get(accion) == 'True'
                or p.get(accion) == 'true'
            )
            for p in permisos
        )

        tiene_permiso = tiene_permiso_legacy
        if not tiene_permiso and id_rol:
            tiene_permiso = await permiso_repository.tiene_permiso(id_rol, modulo, accion)

        if not tiene_permiso:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"No tienes permiso de '{accion}' para el módulo '{modulo}'",
            )
        return current_user

    return controlador_permisos
import re

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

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


async def get_current_user(auth: HTTPAuthorizationCredentials = Depends(security)):
    payload = decodificar_token(auth.credentials)
    if not payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token inválido o expirado",
        )

    user_id = payload.get("sub")
    usuarios = await obtenerUsuarios({"id": user_id})
    if not usuarios:
        raise HTTPException(status_code=404, detail="Usuario no encontrado")

    usuario = usuarios[0]

    if usuario.get('estado') != 1:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Usuario inactivo. Contacte al administrador.",
        )

    id_rol = usuario.get('id_rolfk')
    roles = await obtener_roles({"id": id_rol}) if id_rol else []
    if not roles or roles[0].get("estado") != 1:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Rol inactivo o no asignado. Contacte al administrador.",
        )

    usuario["rol"] = roles[0]
    usuario["permisos"] = roles[0].get("permisos", [])

    return usuario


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
            try:
                tiene_permiso = await permiso_repository.tiene_permiso(id_rol, modulo, accion)
            except Exception:
                tiene_permiso = False

        if not tiene_permiso:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"No tienes permiso de '{accion}' para el módulo '{modulo}'",
            )
        return current_user

    return controlador_permisos
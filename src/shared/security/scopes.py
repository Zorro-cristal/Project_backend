"""Middleware / dependencia de autorización basada en scopes JWT.

Provee ``checkScope``, una dependencia reutilizable de FastAPI que:

1. Extrae y verifica el token JWT del encabezado ``Authorization: Bearer <token>``.
2. Extrae el array de ``scopes`` del payload del token.
3. Valida si el scope requerido está presente.
4. Si NO lo tiene, responde ``403 Forbidden`` con el mensaje
   ``{"message": "No tiene permisos suficientes para esta operación"}``.
5. Si SÍ lo tiene, permite el paso al controlador.

Uso típico:

    @router.get(
        "/ventas",
        dependencies=[Depends(checkScope("ventas:leer"))],
    )
    async def obtener_ventas():
        ...
"""

from collections.abc import AsyncIterator, Callable

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from src.configs.empresas import obtener_empresa_habilitada
from src.infraestructura.config.tenant_context import (
    establecer_empresa_actual, restaurar_empresa_actual)
from src.shared.security.auth_handler import decodificar_token

# Objeto reutilizable que extrae el esquema ``Authorization: Bearer <token>``.
security = HTTPBearer(auto_error=False)

# Mensaje estándar de respuesta cuando el usuario no tiene el scope.
MENSAJE_SIN_PERMISOS = "No tiene permisos suficientes para esta operación"


def _extraer_payload_del_token(
    credentials: HTTPAuthorizationCredentials | None,
) -> dict:
    """Extrae un access token firmado con claims mínimos de sesión."""
    if credentials is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Credenciales de autenticación no proporcionadas",
        )

    payload = decodificar_token(credentials.credentials)
    if (
        payload.get("token_type") != "access"
        or not payload.get("sub")
        or payload.get("id_empresa") is None
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="El token no contiene una sesión de empresa válida.",
        )
    return payload

def checkScope(required_scope: str) -> Callable:
    """Crea una dependencia que valida que el usuario posea un scope.

    Args:
        required_scope: Scope obligatorio en formato ``"recurso:accion"``
            (ej. ``"ventas:leer"``).

    Returns:
        Una dependencia asíncrona de FastAPI que lanza un ``403 Forbidden``
        si el scope requerido no está presente en el token, o que permite el
        paso devolviendo el payload del usuario autenticado.
    """

    async def scope_dependency(
        credentials: HTTPAuthorizationCredentials | None = Depends(security),
    ) -> AsyncIterator[dict]:
        payload = _extraer_payload_del_token(credentials)
        id_empresa = payload["id_empresa"]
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

        scopes = payload.get("scopes") or []
        if not isinstance(scopes, list):
            scopes = []

        if required_scope not in scopes:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=MENSAJE_SIN_PERMISOS,
            )

        tenant_token = establecer_empresa_actual(empresa.id)
        try:
            yield payload
        finally:
            restaurar_empresa_actual(tenant_token)

    return scope_dependency

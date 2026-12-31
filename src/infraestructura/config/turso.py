"""Configuración de conexión HTTP a la base de datos Turso."""

from __future__ import annotations

from typing import Any

import libsql

from src.configs.empresas import obtener_empresa_habilitada
from src.configs.settings import get_settings
from src.infraestructura.config.tenant_context import (EmpresaId,
                                                       obtener_empresa_actual)


def get_turso_connection(id_empresa: EmpresaId | None = None) -> Any:
    """Crea una conexión remota a Turso usando variables de entorno.

    La conexión se crea por operación para evitar compartir conexiones HTTP entre
    ejecuciones concurrentes de FastAPI/Vercel.
    """
    settings = get_settings()
    auth_token = settings.TURSO_AUTH_TOKEN
    tenant_id = id_empresa if id_empresa is not None else obtener_empresa_actual()

    if tenant_id is None:
        raise RuntimeError("No se puede conectar sin un tenant activo.")
    if not auth_token:
        raise RuntimeError("Configura TURSO_AUTH_TOKEN en el entorno.")

    try:
        empresa = obtener_empresa_habilitada(tenant_id)
    except Exception as exc:
        raise RuntimeError("No se pudo cargar la configuración de empresas.") from exc
    if empresa is None:
        raise RuntimeError("La empresa no existe o está deshabilitada.")

    return libsql.connect(database=empresa.database_url, auth_token=auth_token)

import asyncio
from typing import Any

from src.infraestructura.config.turso import get_turso_connection


async def conexion_turso(id_empresa: str | int) -> dict[str, Any]:
    """Comprueba una base Turso sin acceder a una tabla de negocio."""

    def check_connection() -> None:
        connection = get_turso_connection(id_empresa)
        try:
            connection.execute("SELECT 1").fetchone()
        finally:
            connection.close()

    try:
        await asyncio.to_thread(check_connection)
        return {
            "conexion": True,
            "id": id_empresa,
        }
    except Exception:
        return {
            "conexion": False,
            "id": id_empresa,
        }


async def conexion_supabase(
    verificar_autenticacion: bool = False,
    tabla_prueba: str | None = None,
) -> dict[str, Any]:
    """Alias temporal para los imports históricos del health check."""
    del verificar_autenticacion, tabla_prueba
    raise RuntimeError("La comprobación requiere un identificador de empresa.")

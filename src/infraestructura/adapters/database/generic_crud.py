from __future__ import annotations

import asyncio
import re
from datetime import date, datetime, timezone
from typing import Any, Callable

from src.infraestructura.config.turso import get_turso_connection

TABLE_PRIMARY_KEYS: dict[str, str] = {
    "personas": "cedula",
    "roles": "id",
    "permisos": "id",
    "permisos_roles": "id",
    "audit_login": "id",
    "marcas": "id",
    "categorias": "id",
    "precios": "id",
    "productos": "id",
    "detalles_producto": "cod_barra",
    "detalles_precio": "id",
    "ingredientes": "id",
    "usuarios": "id",
    "proveedores": "id",
    "clientes": "id",
    "vendedores": "id",
    "locales": "id",
    "mesas": "id",
    "stocks": "id",
    "cajas": "id",
    "timbrados": "id",
    "secuencias_venta": "id",
    "ventas": "id",
    "detalle_venta": "id",
    "compras": "id",
    "detalle_compra": "id_detalle_compra",
    "egresos": "id",
    "ordenes": "id",
    "reservas": "id",
    "cuotas_venta": "id",
    "pagos_venta": "id",
    "cuotas_compra": "id",
    "pagos_compra": "id",
}

# (tabla principal, nombre de relación) -> (tabla relacionada, columna principal,
# columna relacionada, relación de uno a muchos).
RELATIONSHIPS: dict[tuple[str, str], tuple[str, str, str, bool]] = {
    ("productos", "marcas"): ("marcas", "id_marcafk", "id", False),
    ("productos", "detalles_producto"): ("detalles_producto", "id", "id_productofk", True),
    ("detalle_venta", "detalles_producto"): ("detalles_producto", "id_detalleproductofk", "cod_barra", False),
    ("detalles_producto", "productos"): ("productos", "id_productofk", "id", False),
    ("detalles_producto_con_stock", "productos"): ("productos", "id_productofk", "id", False),
    ("detalles_producto", "detalles_precio"): ("detalles_precio", "cod_barra", "id_detalleproductofk", True),
    ("detalles_producto_con_stock", "detalles_precio"): ("detalles_precio", "cod_barra", "id_detalleproductofk", True),
    ("detalles_precio", "precios"): ("precios", "id_preciofk", "id", False),
    ("detalles_precio", "id_preciofk"): ("precios", "id_preciofk", "id", False),
    ("detalles_precio", "detalles_producto"): ("detalles_producto", "id_detalleproductofk", "cod_barra", False),
    ("precios", "detalles_precio"): ("detalles_precio", "id", "id_preciofk", True),
    ("permisos_roles", "permisos"): ("permisos", "id_permisofk", "id", False),
    ("permisos_roles", "roles"): ("roles", "id_rolfk", "id", False),
    ("usuarios", "personas"): ("personas", "id_personafk", "cedula", False),
    ("usuarios", "roles"): ("roles", "id_rolfk", "id", False),
    ("vendedores", "usuarios"): ("usuarios", "id_usuariofk", "id", False),
    ("cajas", "usuarios"): ("usuarios", "id_usuariofk", "id", False),
    ("clientes", "personas"): ("personas", "id_personafk", "cedula", False),
    ("proveedores", "personas"): ("personas", "id_personafk", "cedula", False),
    ("mesas", "locales"): ("locales", "id_localfk", "id", False),
    ("ordenes", "mesas"): ("mesas", "id_mesafk", "id", False),
    ("egresos", "cajas"): ("cajas", "id_cajafk", "id", False),
}

_IDENTIFIER = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")
_EXACT_JOIN_FIELDS = {"alias", "nombre", "nombres", "ruc", "razon_social"}


def _identifier(value: str) -> str:
    if not _IDENTIFIER.fullmatch(value):
        raise ValueError(f"Identificador SQL no válido: {value!r}")
    return f'"{value}"'


def _split_projection(projection: str) -> list[str]:
    parts: list[str] = []
    depth = 0
    start = 0
    for index, char in enumerate(projection):
        if char == "(":
            depth += 1
        elif char == ")":
            depth -= 1
            if depth < 0:
                raise ValueError(f"Proyección inválida: {projection!r}")
        elif char == "," and depth == 0:
            parts.append(projection[start:index].strip())
            start = index + 1
    if depth != 0:
        raise ValueError(f"Proyección inválida: {projection!r}")
    final = projection[start:].strip()
    if final:
        parts.append(final)
    return parts
from __future__ import annotations

import asyncio
from datetime import datetime, timezone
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


def _identifier(value: str) -> str:
    if not value or not all(char.isalnum() or char == "_" for char in value):
        raise ValueError(f"Identificador SQL no valido: {value!r}")
    return f'"{value}"'


def _db_value(value: Any) -> Any:
    if isinstance(value, (dict, list, tuple)):
        return str(value)
    if isinstance(value, datetime):
        return value.isoformat()
    if isinstance(value, bool):
        return 1 if value else 0
    return value


def _rows(connection: Any, sql: str, params: tuple[Any, ...] = ()) -> list[dict[str, Any]]:
    cursor = connection.execute(sql, params)
    columns = [description[0] for description in (cursor.description or [])]
    return [dict(zip(columns, row)) for row in cursor.fetchall()] if columns else []


def _with_connection(operation: Callable[[Any], Any]) -> Any:
    connection = get_turso_connection()
    try:
        result = operation(connection)
        connection.commit()
        return result
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()


def _filter_sql(table: str, filters: dict[str, Any] | None) -> tuple[list[str], list[Any]]:
    clauses: list[str] = []
    values: list[Any] = []
    compound = (filters or {}).pop("__filtro_compuesto", None) if filters else None

    for field, value in (filters or {}).items():
        if field.startswith("__"):
            continue

        field_name = field
        operator = "="
        suffixes = {
            "_menor_que": "<",
            "_inicio": ">=",
            "_fin": "<=",
        }
        for suffix, comparison in suffixes.items():
            if field_name.endswith(suffix):
                field_name = field_name[: -len(suffix)]
                operator = comparison
                break
        if field_name.endswith("_distinto"):
            field_name = field_name[:-len("_distinto")]
            operator = "!="

        if field_name == "mostrar_inactivo":
            value = _db_value(value)
            if value == 1 or value is True:
                clauses.append(f"{_identifier(table)}.estado = 0")
                values.append(0)
            continue

        if "." in field_name:
            column = _identifier(field_name)
        else:
            column = f"{_identifier(table)}.{_identifier(field_name)}"
        if isinstance(value, (list, tuple, set)):
            items = list(value)
            if not items:
                clauses.append("0 = 1")
                continue
            placeholders = ", ".join("?" for _ in items)
            clauses.append(f"{column} IN ({placeholders})")
            values.extend(items)
        elif value is None:
            clauses.append(f"{column} IS NULL")
        elif field_name == "nombre":
            clauses.append(f"{column} LIKE ?")
            values.append(f"%{_db_value(value)}%")
        elif field_name == "nombre":
            clauses.append(f"{column} LIKE ?")
            values.append(f"%{_db_value(value)}%")
        else:
            clauses.append(f"{column} {operator} ?")
            values.append(_db_value(value))

    if compound:
        if isinstance(compound, (tuple, list)) and len(compound) == 2:
            expression, compound_values = compound
        elif isinstance(compound, str):
            expression = compound
            compound_values = []
        else:
            raise ValueError("El filtro compuesto debe incluir una expresion y sus valores")
        clauses.append(f"({expression})")
        if isinstance(compound_values, (list, tuple, set)):
            values.extend(compound_values)

    return clauses, values


async def get(
    table: str,
    filters: dict[str, Any] | None = None,
    limit: int = 100,
    offset: int = 0,
    order_by: str | None = None,
    order_desc: bool = True,
    columns: str = "*",
    joins: list[dict[str, Any]] | None = None,
) -> list[dict[str, Any]]:
    def operation(connection: Any) -> list[dict[str, Any]]:
        clauses, parameters = _filter_sql(table, dict(filters or {}))
        join_sql: list[str] = []
        selected_columns = [f"{_identifier(table)}.*"]
        nested_projections: list[tuple[dict[str, Any], dict[str, str]]] = []
        for index, join in enumerate(joins or []):
            join_table = join.get("table")
            foreign_key = join.get("foreign_key")
            primary_key = join.get("primary_key", "id")
            join_type = str(join.get("type", "LEFT")).upper()
            source_table = join.get("source_table", table)
            if join_table and foreign_key:
                join_sql.append(
                    f"{join_type} JOIN {_identifier(join_table)} "
                    f"ON {_identifier(source_table)}.{_identifier(foreign_key)} = "
                    f"{_identifier(join_table)}.{_identifier(primary_key)}"
                )
                columns = dict(join.get("columns") or {})
                if join.get("result_key"):
                    columns.setdefault(primary_key, primary_key)
                    projection_aliases = {}
                    for column, result_field in columns.items():
                        alias = f"__join_{index}_{column}"
                        selected_columns.append(
                            f"{_identifier(join_table)}.{_identifier(column)} "
                            f"AS {_identifier(alias)}"
                        )
                        projection_aliases[result_field] = alias
                    nested_projections.append((join, projection_aliases))
                else:
                    selected_columns.extend(
                        f"{_identifier(join_table)}.{_identifier(column)} "
                        f"AS {_identifier(alias)}"
                        for column, alias in columns.items()
                    )

        sql = f"SELECT {', '.join(selected_columns)} FROM {_identifier(table)}"
        if join_sql:
            sql += " " + " ".join(join_sql)
        if clauses:
            sql += " WHERE " + " AND ".join(clauses)
        if order_by:
            sql += f" ORDER BY {_identifier(order_by)} {'DESC' if order_desc else 'ASC'}"
        if limit is not None:
            sql += " LIMIT ? OFFSET ?"
            parameters.extend([max(0, limit), max(0, offset)])

        print(f"DEBUG SQL: {sql}")
        print(f"DEBUG PARAMS: {tuple(parameters)}")

        rows = _rows(connection, sql, tuple(parameters))
        for row in rows:
            for join, projection_aliases in nested_projections:
                related = {
                    field: row.pop(alias)
                    for field, alias in projection_aliases.items()
                }
                if related.get(join.get("primary_key", "id")) is None:
                    related = None

                parent_key = join.get("parent_key")
                if parent_key:
                    parent = row.get(parent_key)
                    if parent is not None:
                        parent[join["result_key"]] = related
                else:
                    row[join["result_key"]] = related

        return rows

    return await asyncio.to_thread(_with_connection, operation)


async def insert(table: str, data: dict[str, Any]) -> dict[str, Any]:
    payload = dict(data)
    primary_key = TABLE_PRIMARY_KEYS.get(table)
    if primary_key == "id" and payload.get(primary_key) == 0:
        payload.pop(primary_key)
    if table not in {"secuencias_venta", "audit_login"} and "fecha_creado" not in payload:
        payload["fecha_creado"] = datetime.now(timezone.utc).isoformat()

    def operation(connection: Any) -> dict[str, Any]:
        fields = list(payload)
        if not fields:
            raise ValueError("No hay campos para insertar")
        field_sql = ", ".join(_identifier(field) for field in fields)
        placeholders = ", ".join("?" for _ in fields)
        sql = f"INSERT INTO {_identifier(table)} ({field_sql}) VALUES ({placeholders})"
        print(f"DEBUG INSERT SQL: {sql}")
        print(f"DEBUG INSERT PARAMS: {tuple(_db_value(payload[field]) for field in fields)}")
        cursor = connection.execute(
            sql,
            tuple(_db_value(payload[field]) for field in fields),
        )
        key = primary_key or "id"
        row_id = payload.get(key)
        if row_id is None and key == "id":
            row_id = cursor.lastrowid
        rows = _rows(
            connection,
            f"SELECT * FROM {_identifier(table)} WHERE {_identifier(key)} = ? LIMIT 1",
            (row_id,),
        )
        return rows[0] if rows else payload

    return await asyncio.to_thread(_with_connection, operation)


async def update(table: str, id: Any, updates: dict[str, Any], key: str = "id") -> dict[str, Any]:
    def operation(connection: Any) -> dict[str, Any]:
        if not updates:
            rows = _rows(
                connection,
                f"SELECT * FROM {_identifier(table)} WHERE {_identifier(key)} = ? LIMIT 1",
                (id,),
            )
            if not rows:
                raise LookupError(f"No se encontró registro con {key} {id}")
            return rows[0]

        assignments = ", ".join(f"{_identifier(field)} = ?" for field in updates)
        sql = f"UPDATE {_identifier(table)} SET {assignments} WHERE {_identifier(key)} = ?"
        print(f"DEBUG UPDATE SQL: {sql}")
        print(f"DEBUG UPDATE PARAMS: {tuple(_db_value(value) for value in updates.values()) + (id,)}")
        connection.execute(
            sql,
            tuple(_db_value(value) for value in updates.values()) + (id,),
        )
        rows = _rows(
            connection,
            f"SELECT * FROM {_identifier(table)} WHERE {_identifier(key)} = ? LIMIT 1",
            (id,),
        )
        if not rows:
            raise LookupError(f"No se encontró registro con {key} {id}")
        return rows[0]

    return await asyncio.to_thread(_with_connection, operation)


async def increment(table: str, id: Any, column: str, key: str = "id") -> dict[str, Any]:
    def operation(connection: Any) -> dict[str, Any]:
        rows = _rows(
            connection,
            f"UPDATE {_identifier(table)} SET {_identifier(column)} = COALESCE({_identifier(column)}, 0) + 1 "
            f"WHERE {_identifier(key)} = ? RETURNING *",
            (id,),
        )
        if not rows:
            raise LookupError(f"No se encontró registro con {key} {id}")
        return rows[0]

    return await asyncio.to_thread(_with_connection, operation)


async def soft_delete(table: str, id: Any) -> dict[str, Any]:
    return await update(table, id, {"estado": 0})


async def count(table: str, filters: dict[str, Any] | None = None) -> int:
    def operation(connection: Any) -> int:
        clauses, parameters = _filter_sql(table, dict(filters or {}))
        sql = f"SELECT COUNT(*) AS total FROM {_identifier(table)}"
        if clauses:
            sql += " WHERE " + " AND ".join(clauses)
        rows = _rows(connection, sql, tuple(parameters))
        return int(rows[0]["total"]) if rows else 0

    return await asyncio.to_thread(_with_connection, operation)

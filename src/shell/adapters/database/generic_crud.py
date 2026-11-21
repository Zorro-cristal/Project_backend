# This file has been moved to src/infraestructura/adapters/database/generic_crud.pyield_name, operator = field.removesuffix("_menor_que"), "<"
        elif field.endswith("_inicio"):
            field_name, operator = field.removesuffix("_inicio"), ">="
        elif field.endswith("_fin"):
            field_name, operator = field.removesuffix("_fin"), "<="
        elif field.endswith("_distinto"):
            field_name = field.removesuffix("_distinto")
                    
        # En consultas con JOINs, siempre calificar el campo con la tabla base
        # para evitar columnas ambiguas como id_clientefk, id_mesafk o id.
        if "." not in field:
            if field_name == "id":
                primary_key = TABLE_PRIMARY_KEYS.get(table, "id")
                field_sql = f"{_identifier(table)}.{_identifier(primary_key)}"
            else:
                field_sql = f"{_identifier(table)}.{_identifier(field_name)}"
        else:
            field_sql = _identifier(field_name)

        if isinstance(value, (list, tuple, set)):
            items = list(value)
            if not items:
                clauses.append("0 = 1")
                continue
            placeholders = ", ".join("?" for _ in items)
            if field.endswith("_distinto"):
                clauses.append(f"{field_sql} NOT IN ({placeholders})")
            else:
                clauses.append(f"{field_sql} IN ({placeholders})")
            values.extend(items)
        elif value is not None and field.endswith("estado_distinto"):
            clauses.append(f"{field_sql} != ?")
            values.append(value)
        elif value is None:
            clauses.append(f"{field_sql} IS NULL" if operator == "=" else f"{field_sql} {operator} NULL")
        else:
            clauses.append(f"{field_sql} {operator} ?")
            values.append(value)

    if filtro_compuesto:
        if isinstance(filtro_compuesto, tuple):
            expression, filter_values = filtro_compuesto
            clauses.append(f"({expression})")
            values.extend(filter_values)
        else:
            clauses.append(f"({filtro_compuesto})")

    return clauses, values


def _single_filter(field: str, value: Any, table_alias: str) -> tuple[list[str], list[Any]]:
    column = f"{table_alias}.{_identifier(field)}"
    if isinstance(value, (list, tuple, set)):
        items = list(value)
        if not items:
            return ["0 = 1"], []
        return [f"{column} IN ({', '.join('?' for _ in items)})"], items
    if value is None:
        return [f"{column} IS NULL"], []
    return [f"{column} = ?"], [value]


def _hydrate_relations(
    connection: Any,
    table: str,
    records: list[dict[str, Any]],
    projection: str,
    depth: int = 0,
) -> list[dict[str, Any]]:
    if depth > 6:
        raise ValueError("La proyección excede la profundidad máxima de relaciones (6).")

    projection_items = _split_projection(projection or "*")
    include_all = "*" in projection_items
    scalar_items: list[tuple[str, str]] = []
    relation_items: list[tuple[str, str, list[str], bool]] = []
    for item in projection_items:
        output_name, source_name, nested, is_inner = _parse_projection_item(item)
        if nested is None:
            if source_name != "*":
                scalar_items.append((output_name, source_name))
        else:
            relation_items.append((output_name, source_name, nested, is_inner))

    result: list[dict[str, Any]] = []
    for record in records:
        projected = dict(record) if include_all else {
            output: record.get(source) for output, source in scalar_items
        }
        result.append(projected)

    for output_name, relation_name, nested_items, is_inner in relation_items:
        related_table, source_key, related_key, is_many = _relationship(table, relation_name)
        parent_values = list(dict.fromkeys(
            record.get(source_key) for record in records if record.get(source_key) is not None
        ))
        related_records: list[dict[str, Any]] = []
        related_keys: list[Any] = []
        if parent_values:
            placeholders = ", ".join("?" for _ in parent_values)
            related_records = _fetch_dicts(
                connection,
                f"SELECT * FROM {_identifier(related_table)} "
                f"WHERE {_identifier(related_key)} IN ({placeholders})",
                tuple(parent_values),
            )
            related_keys = [related_record.get(related_key) for related_record in related_records]
            related_records = _hydrate_relations(
                connection,
                related_table,
                related_records,
                ", ".join(nested_items) or "*",
                depth + 1,
            )

        related_map: dict[Any, list[dict[str, Any]]] = {}
        for related_key_value, related_record in zip(related_keys, related_records):
            related_map.setdefault(related_key_value, []).append(related_record)

        for index, source_record in enumerate(records):
            matches = related_map.get(source_record.get(source_key), [])
            result[index][output_name] = matches if is_many else (matches[0] if matches else None)

        if is_inner:
            result = [row for row in result if row.get(output_name)]

    return result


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


def _sync_update(connection: Any, table: str, row_id: Any, updates: dict[str, Any], key: str) -> dict[str, Any]:
    if not updates:
        existing = _fetch_dicts(
            connection,
            f"SELECT * FROM {_identifier(table)} WHERE {_identifier(key)} = ? LIMIT 1",
            (row_id,),
        )
        if existing:
            return existing[0]
        raise LookupError(f"No se encontró registro con {key} {row_id} en {table}")

    assignments = ", ".join(f"{_identifier(field)} = ?" for field in updates)
    params = tuple(updates.values()) + (row_id,)
    connection.execute(
        f"UPDATE {_identifier(table)} SET {assignments} WHERE {_identifier(key)} = ?",
        tuple(_db_value(value) for value in params),
    )
    rows = _fetch_dicts(
        connection,
        f"SELECT * FROM {_identifier(table)} WHERE {_identifier(key)} = ? LIMIT 1",
        (row_id,),
    )
    if not rows:
        raise LookupError(f"No se encontró registro con {key} {row_id} en {table}")
    return rows[0]


async def insert(table: str, data: dict[str, Any]) -> dict[str, Any]:
    payload = dict(data)
    primary_key = TABLE_PRIMARY_KEYS.get(table)
    if table not in {"secuencias_venta", "audit_login"} and (
        "fecha_creado" not in payload or payload["fecha_creado"] is None
    ):
        payload["fecha_creado"] = datetime.now(timezone.utc).isoformat()

    def operation(connection: Any) -> dict[str, Any]:
        if primary_key and payload.get(primary_key) is not None:
            existing = _fetch_dicts(
                connection,
                f"SELECT * FROM {_identifier(table)} WHERE {_identifier(primary_key)} = ? LIMIT 1",
                (payload[primary_key],),
            )
            if existing:
                return _sync_update(connection, table, payload[primary_key], payload, primary_key)

        fields = list(payload)
        field_sql = ", ".join(_identifier(field) for field in fields)
        placeholders = ", ".join("?" for _ in fields)
        cursor = connection.execute(
            f"INSERT INTO {_identifier(table)} ({field_sql}) VALUES ({placeholders})",
            tuple(_db_value(payload[field]) for field in fields),
        )
        if primary_key and payload.get(primary_key) is not None:
            row_id = payload[primary_key]
            key = primary_key
        elif cursor.lastrowid is not None:
            row_id, key = cursor.lastrowid, primary_key
        else:
            return payload
        rows = _fetch_dicts(
            connection,
            f"SELECT * FROM {_identifier(table)} WHERE {_identifier(key)} = ? LIMIT 1",
            (row_id,),
        )
        if not rows:
            raise RuntimeError(f"Se insertó en {table}, pero no se pudo recuperar la fila creada.")
        return rows[0]

    return await asyncio.to_thread(_with_connection, operation)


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
        clauses, parameters = _filter_sql(table, filters)

        join_sql: list[str] = []
        for join_config in joins or []:
            join_table = join_config.get("table")
            foreign_key = join_config.get("foreign_key")
            primary_key = join_config.get("primary_key", "id")
            join_type = str(join_config.get("type", "LEFT")).upper()
            source_table = join_config.get("source_table", table)
            if not all((join_table, foreign_key, primary_key)):
                continue

            join_sql.append(
                f"{join_type} JOIN {_identifier(join_table)} "
                f"ON {_identifier(source_table)}.{_identifier(foreign_key)} = {_identifier(join_table)}.{_identifier(primary_key)}"
            )

        sql = f"SELECT {_identifier(table)}.* FROM {_identifier(table)}"
        if join_sql:
            sql += " " + " ".join(join_sql)
        if clauses:
            sql += " WHERE " + " AND ".join(clauses)
        if order_by:
            order_fields = [f"{_identifier(order_by)} {'DESC' if order_desc else 'ASC'}"]
            if "id" not in order_by and table not in {
                "detalles_producto",
                "detalles_producto_con_stock",
                "personas",
            }:
                order_fields.append(f'"id" {"DESC" if order_desc else "ASC"}')
            sql += " ORDER BY " + ", ".join(order_fields)
        sql += " LIMIT ? OFFSET ?"
        print(sql)
        parameters.extend((-1 if limit is None else max(0, limit), max(0, offset)))
        records = _fetch_dicts(connection, sql, tuple(parameters))
        return _hydrate_relations(connection, table, records, columns)

    return await asyncio.to_thread(_with_connection, operation)


async def update(
    table: str,
    id: Any,
    updates: dict[str, Any],
    key: str = "id",
) -> dict[str, Any]:
    return await asyncio.to_thread(
        _with_connection,
        lambda connection: _sync_update(connection, table, id, updates, key),
    )


async def increment(table: str, id: Any, column: str, key: str = "id") -> dict[str, Any]:
    """Incrementa atómicamente una columna entera y devuelve la fila resultante."""
    def operation(connection: Any) -> dict[str, Any]:
        rows = _fetch_dicts(
            connection,
            f"UPDATE {_identifier(table)} "
            f"SET {_identifier(column)} = COALESCE({_identifier(column)}, 0) + 1 "
            f"WHERE {_identifier(key)} = ? RETURNING *",
            (id,),
        )
        if not rows:
            raise LookupError(f"No se encontró registro con {key} {id} en {table}")
        return rows[0]

    return await asyncio.to_thread(_with_connection, operation)


async def soft_delete(table: str, id: Any) -> dict[str, Any]:
    return await update(table, id, {"estado": 0})


async def count(table: str, filters: dict[str, Any] | None = None) -> int:
    def operation(connection: Any) -> int:
        clauses, parameters = _filter_sql(table, filters)
        sql = f"SELECT COUNT(*) AS total FROM {_identifier(table)}"
        if clauses:
            sql += " WHERE " + " AND ".join(clauses)
        rows = _fetch_dicts(connection, sql, tuple(parameters))
        return int(rows[0]["total"]) if rows else 0

    return await asyncio.to_thread(_with_connection, operation)

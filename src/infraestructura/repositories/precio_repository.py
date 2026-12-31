from src.shell.adapters.database.generic_crud import get, insert, update
from src.shell.utils import prepararPayloadDb


async def obtenerPrecio(filtros=None, limite=100, offset=0, columnas="*"):
    columnas_consulta = columnas
    if columnas_consulta == "*":
        columnas_consulta = "*, detalles_precio(*)"
    filtros = dict(filtros or {})
    cod_barra = filtros.pop("cod_barra", None)
    producto = filtros.pop("producto", None)

    precios = await get(
        'precios',
        filters=filtros,
        limit=limite,
        offset=offset,
        columns=columnas_consulta,
    )
    if not precios:
        return precios

    for precio in precios:
        relaciones = await get(
            "detalles_precio",
            filters={"id_preciofk": precio.get("id")},
            limit=1000,
        )
        codigos = []
        nombres_producto = []
        for relacion in relaciones:
            cod_barras = relacion.get("id_detalleproductofk")
            if cod_barras:
                codigos.append(str(cod_barras))
                detalles = await get(
                    "detalles_producto",
                    filters={"cod_barra": cod_barras},
                    limit=1,
                )
                if detalles:
                    productos = await get(
                        "productos",
                        filters={"id": detalles[0].get("id_productofk")},
                        limit=1,
                    )
                    if productos:
                        nombres_producto.append(str(productos[0].get("nombre") or ""))
        precio["cod_barra"] = codigos[0] if codigos else None
        precio["producto"] = nombres_producto[0] if nombres_producto else None

    if cod_barra:
        precios = [
            precio for precio in precios
            if cod_barra.lower() in str(precio.get("cod_barra") or "").lower()
        ]
    if producto:
        precios = [
            precio for precio in precios
            if producto.lower() in str(precio.get("producto") or "").lower()
        ]
    return precios


async def crearPrecio(datos: dict) -> dict:
    payload = prepararPayloadDb(datos)

    # Asegurar NOT NULL en BD
    if payload.get('valido_desde') is None:
        raise ValueError('valido_desde es obligatorio (NOT NULL en precios)')

    # Normalizar las fechas para almacenarlas como texto ISO en SQLite/libSQL.
    if hasattr(payload['valido_desde'], 'isoformat'):
        payload['valido_desde'] = payload['valido_desde'].isoformat()

    if 'valido_hasta' in payload and payload['valido_hasta'] is not None:
        if hasattr(payload['valido_hasta'], 'isoformat'):
            payload['valido_hasta'] = payload['valido_hasta'].isoformat()

    return await insert('precios', payload)

async def crearDetallePrecio(datos: dict) -> dict:
    payload = prepararPayloadDb(datos)
    return await insert('detalles_precio', payload)

async def actualizarPrecio(datos: dict, id: int | None = None) -> dict:
    payload = prepararPayloadDb(datos)
    if 'valido_hasta' in payload:
        payload['valido_hasta'] = payload.pop('valido_hasta')

    if id is None:
        return await insert('precios', payload)
    return await update('precios', id, payload)


async def vincular_precio_detalle(precio_id: int, detalle_cod: str) -> dict:
    payload = {
        'id_preciofk': precio_id,
        'id_detalleproductofk': detalle_cod
    }
    return await insert('detalles_precio', payload)
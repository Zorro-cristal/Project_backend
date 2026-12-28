from abc import ABC
from typing import Any, Dict, List, Optional, Union

from src.domain.entities.venta import Venta
from src.domain.repositories.venta_repository import VentaRepository
from src.shell.adapters.database.generic_crud import get, insert, update
from src.shell.utils import normalizar_booleanos, prepararPayloadDb


class VentaRepositoryImpl(VentaRepository):
    async def obtener_por_id(self, id: int) -> Optional[Venta]:
        results = await get('ventas', filters={"id": id})
        if not results:
            return None
        item = results[0]
        # Mapeo manual para asegurar que los campos coincidan con la entidad de dominio
        return Venta(
            id=item.get("id"),
            fecha=item.get("fecha"),
            total_cuotas=item.get("total_cuotas"),
            monto_entrega=float(item.get("monto_entrega") or 0),
            tipo_credito=item.get("tipo_credito"),
            estado=item.get("estado"),
            cod_num=item.get("cod_num"),
            clima=item.get("clima"),
            temperatura=item.get("temperatura"),
            humedad=item.get("humedad"),
            velocidad_viento=float(item.get("velocidad_viento") or 0),
            lluvia=float(item.get("lluvia") or 0),
            precipitaciones=float(item.get("precipitaciones") or 0),
            evento_festivo=bool(item.get("evento_festivo")),
            cantidad_personas=item.get("cantidad_personas"),
            ocupacion=None, # El campo ocupacion en el modelo es time y no mapeamos directamente aquí
            id_cliente=item.get("id_clientefk"),
            id_cobrador=item.get("id_cobradorfk"),
            id_secuencias_venta=item.get("id_secuencias_ventafk"),
            fecha_creado=item.get("fecha_creado"),
            actualizado_por=item.get("actualizado_por")
        )

    async def obtener_por_filtros(
        self, 
        filtros: Optional[Dict[str, Any]] = None, 
        limite: Optional[int] = 100, 
        offset: Optional[int] = 0,
        columnas: str = "*",
        joins: Optional[list[dict[str, Any]]] = None,
    ) -> List[Venta]:
        # Definir joins por defecto si no se proporcionan
        if joins is None:
            joins = [
                {"table": "locales", "foreign_key": "id_localfk", "primary_key": "id", "name_field": "local"},
                {"table": "secuencias_venta", "foreign_key": "id_secuencias_ventafk", "primary_key": "id", "name_field": "secuencia"}
            ]

        # Definir columnas incluyendo la subconsulta para monto_total
        if columnas == "*":
            columnas = """
                ventas.*, 
                local.*, 
                (SELECT SUM(precio * cantidad) FROM detalle_venta WHERE id_ventafk = ventas.id) as monto_total
            """

        results = await get(
            'ventas',
            filtros,
            limite,
            offset,
            columns=columnas,
            joins=joins,
        )
        return [
            Venta(
                id=item.get("id"),
                fecha=item.get("fecha"),
                total_cuotas=item.get("total_cuotas"),
                monto_entrega=float(item.get("monto_entrega") or 0),
                tipo_credito=item.get("tipo_credito"),
                estado=item.get("estado"),
                cod_num=item.get("cod_num"),
                clima=item.get("clima"),
                temperatura=item.get("temperatura"),
                humedad=item.get("humedad"),
                velocidad_viento=float(item.get("velocidad_viento") or 0),
                lluvia=float(item.get("lluvia") or 0),
                precipitaciones=float(item.get("precipitaciones") or 0),
                evento_festivo=bool(item.get("evento_festivo")),
                cantidad_personas=item.get("cantidad_personas"),
                ocupacion=None,
                id_cliente=item.get("id_clientefk"),
                id_cobrador=item.get("id_cobradorfk"),
                id_secuencias_venta=item.get("id_secuencias_ventafk"),
                fecha_creado=item.get("fecha_creado"),
                actualizado_por=item.get("actualizado_por"),
                local=item.get("local"),
                vendedor=item.get("vendedor"),
                monto_total=float(item.get("monto_total") or 0),
                id_local=item.get("id_localfk"),
                id_caja=item.get("id_cajafk")
            ) for item in results
        ]

    async def guardar(self, venta: Venta) -> Venta:
        campos_excluir = ['categoria', 'marca', 'detalles_producto', 'ingredientes']

        # Prepara el payload (excluye campos compuestos)
        payload = prepararPayloadDb({
            "fecha": venta.fecha,
            "total_cuotas": venta.total_cuotas,
            "monto_entrega": venta.monto_entrega,
            "tipo_credito": venta.tipo_credito,
            "estado": venta.estado,
            "cod_num": venta.cod_num,
            "clima": venta.clima,
            "temperatura": venta.temperatura,
            "humedad": venta.humedad,
            "velocidad_viento": venta.velocidad_viento,
            "lluvia": venta.lluvia,
            "precipitaciones": venta.precipitaciones,
            "evento_festivo": int(venta.evento_festivo),
            "cantidad_personas": venta.cantidad_personas,
            "ocupacion": None, # No mapeamos tiempo directamente a payload de este modo
            "id_clientefk": venta.id_cliente,
            "id_cobradorfk": venta.id_cobrador,
            "id_secuencias_ventafk": venta.id_secuencias_venta,
            "id_localfk": venta.id_local,
            "id_cajafk": venta.id_caja,
            "actualizado_por": venta.actualizado_por
        }, exclude_fields=campos_excluir)

        # Si es una actualización (id no es None), filtra los valores None para no sobrescribir datos existentes.
        if venta.id is not None:
            payload = {k: v for k, v in payload.items() if v is not None}

        payload = normalizar_booleanos(
            payload,
            ['pesable', 'perecedero', 'es_ingrediente', 'es_comida'],
            on_insert=venta.id is None,
        )

        if venta.id is None:
            result = await insert('ventas', payload)
            # Asumimos que el resultado contiene el ID generado
            return Venta(
                id=result.get("id"),
                fecha=venta.fecha,
                total_cuotas=venta.total_cuotas,
                monto_entrega=venta.monto_entrega,
                tipo_credito=venta.tipo_credito,
                estado=venta.estado,
                cod_num=venta.cod_num,
                clima=venta.clima,
                temperatura=venta.temperatura,
                humedad=venta.humedad,
                velocidad_viento=venta.velocidad_viento,
                lluvia=venta.lluvia,
                precipitaciones=venta.precipitaciones,
                evento_festivo=venta.evento_festivo,
                cantidad_personas=venta.cantidad_personas,
                ocupacion=None,
                id_cliente=venta.id_cliente,
                id_cobrador=venta.id_cobrador,
                id_secuencias_venta=venta.id_secuencias_venta,
                fecha_creado=venta.fecha_creado,
                actualizado_por=venta.actualizado_por,
                local=venta.local,
                vendedor=venta.vendedor,
                monto_total=venta.monto_total,
                id_local=venta.id_local,
                id_caja=venta.id_caja,
            )
        else:
            result = await update('ventas', venta.id, payload)
            return Venta(
                id=venta.id,
                fecha=venta.fecha,
                total_cuotas=venta.total_cuotas,
                monto_entrega=venta.monto_entrega,
                tipo_credito=venta.tipo_credito,
                estado=venta.estado,
                cod_num=venta.cod_num,
                clima=venta.clima,
                temperatura=venta.temperatura,
                humedad=venta.humedad,
                velocidad_viento=venta.velocidad_viento,
                lluvia=venta.lluvia,
                precipitaciones=venta.precipitaciones,
                evento_festivo=venta.evento_festivo,
                cantidad_personas=venta.cantidad_personas,
                ocupacion=None,
                id_cliente=venta.id_cliente,
                id_cobrador=venta.id_cobrador,
                id_secuencias_venta=venta.id_secuencias_venta,
                fecha_creado=venta.fecha_creado,
                actualizado_por=venta.actualizado_por,
                local=venta.local,
                vendedor=venta.vendedor,
                monto_total=venta.monto_total,
                id_local=venta.id_local,
                id_caja=venta.id_caja,
            )

    async def actualizar(self, id: int, datos: Dict[str, Any]) -> Optional[Venta]:
        campos_excluir = ['categoria', 'marca', 'detalles_producto', 'ingredientes']

        # Prepara el payload (excluye campos compuestos)
        payload = prepararPayloadDb(datos, exclude_fields=campos_excluir)

        # Si es una actualización (id no es None), filtra los valores None para no sobrescribir datos existentes.
        if id is not None:
            payload = {k: v for k, v in payload.items() if v is not None}

        payload = normalizar_booleanos(
            payload,
            ['pesable', 'perecedero', 'es_ingrediente', 'es_comida'],
            on_insert=False,
        )

        result = await update('ventas', id, payload)
        return Venta(
            id=id,
            fecha=datos.get("fecha", "N/A"), # Simplificado para el ejemplo de actualización
            total_cuotas=datos.get("total_cuotas", 0),
            monto_entrega=float(datos.get("monto_entrega", 0)),
            tipo_credito=datos.get("tipo_credito", 0),
            estado=datos.get("estado", 1),
            cod_num=datos.get("cod_num", ""),
            clima=datos.get("clima"),
            temperatura=datos.get("temperatura"),
            humedad=datos.get("humedad"),
            velocidad_viento=float(datos.get("velocidad_viento", 0)),
            lluvia=float(datos.get("lluvia", 0)),
            precipitaciones=float(datos.get("precipitaciones", 0)),
            evento_festivo=bool(datos.get("evento_festivo")),
            cantidad_personas=datos.get("cantidad_personas"),
            ocupacion=None,
            id_cliente=datos.get("id_clientefk"),
            id_cobrador=datos.get("id_cobradorfk"),
            id_secuencias_venta=datos.get("id_secuencias_ventafk"),
            fecha_creado="N/A",
            actualizado_por=datos.get("actualizado_por")
        )


async def obtenerVenta(
    filtros: Optional[Dict[str, Any]] = None,
    limite: int = 100,
    offset: int = 0,
    columnas: str = "*",
    joins: Optional[list[dict[str, Any]]] = None,
) -> List[Dict[str, Any]]:
    repo = VentaRepositoryImpl()
    ventas = await repo.obtener_por_filtros(filtros, limite, offset, columnas, joins)
    return [
        {
            "id": venta.id,
            "fecha": venta.fecha,
            "total_cuotas": venta.total_cuotas,
            "monto_entrega": venta.monto_entrega,
            "tipo_credito": venta.tipo_credito,
            "estado": venta.estado,
            "cod_num": venta.cod_num,
            "clima": venta.clima,
            "temperatura": venta.temperatura,
            "humedad": venta.humedad,
            "velocidad_viento": venta.velocidad_viento,
            "lluvia": venta.lluvia,
            "precipitaciones": venta.precipitaciones,
            "evento_festivo": venta.evento_festivo,
            "cantidad_personas": venta.cantidad_personas,
            "ocupacion": venta.ocupacion,
            "id_clientefk": venta.id_cliente,
            "id_cobradorfk": venta.id_cobrador,
            "id_secuencias_ventafk": venta.id_secuencias_venta,
            "id_localfk": venta.id_local,
            "id_cajafk": venta.id_caja,
            "fecha_creado": venta.fecha_creado,
            "actualizado_por": venta.actualizado_por,
        }
        for venta in ventas
    ]


async def actualizarVenta(datos: Union[Venta, Dict[str, Any]], id: Optional[int] = None):
    repo = VentaRepositoryImpl()
    if isinstance(datos, Venta):
        return await repo.guardar(datos)
    if id is None:
        venta = Venta(
            id=None,
            fecha=datos.get("fecha"),
            total_cuotas=datos.get("total_cuotas"),
            monto_entrega=float(datos.get("monto_entrega", 0)),
            tipo_credito=datos.get("tipo_credito"),
            estado=datos.get("estado", 1),
            cod_num=datos.get("cod_num"),
            clima=datos.get("clima"),
            temperatura=datos.get("temperatura"),
            humedad=datos.get("humedad"),
            velocidad_viento=float(datos.get("velocidad_viento", 0)),
            lluvia=float(datos.get("lluvia", 0)),
            precipitaciones=float(datos.get("precipitaciones", 0)),
            evento_festivo=bool(datos.get("evento_festivo")),
            cantidad_personas=datos.get("cantidad_personas"),
            ocupacion=None,
            id_cliente=datos.get("id_clientefk"),
            id_cobrador=datos.get("id_cobradorfk"),
            id_secuencias_venta=datos.get("id_secuencias_ventafk"),
            fecha_creado=datos.get("fecha_creado"),
            actualizado_por=datos.get("actualizado_por"),
            id_local=datos.get("id_localfk"),
            id_caja=datos.get("id_cajafk"),
        )
        return await repo.guardar(venta)
    return await repo.actualizar(id, datos)


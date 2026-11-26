from datetime import datetime
from pathlib import Path
from typing import Any

import pandas as pd

from src.configs.settings import get_settings
from src.domain.repositories.prediccion_ventas_repository import \
    PrediccionVentasRepository
from src.infraestructura.adapters.prediccion_ventas_adapter import \
    PrediccionVentasAdapter


class PrediccionVentasRepositoryImpl(PrediccionVentasRepository):
    def __init__(self, adapter: PrediccionVentasAdapter | None = None):
        self.adapter = adapter or PrediccionVentasAdapter()

    def obtenerHistorialVentas(self, limite: int | None = None) -> pd.DataFrame:
        from src.infraestructura.config.turso import get_turso_connection

        connection = get_turso_connection()
        try:
            ventas_cursor = connection.execute(
                "SELECT id, fecha, evento_festivo, clima, temperatura, humedad FROM ventas"
            )
            ventas_columns = [column[0] for column in ventas_cursor.description or []]
            ventas_data = [dict(zip(ventas_columns, row)) for row in ventas_cursor.fetchall()]

            detalles_cursor = connection.execute(
                "SELECT id_ventafk, cantidad, precio, descuento FROM detalle_venta"
            )
            detalles_columns = [column[0] for column in detalles_cursor.description or []]
            detalles_data = [dict(zip(detalles_columns, row)) for row in detalles_cursor.fetchall()]
        finally:
            connection.close()

        if not ventas_data:
            return pd.DataFrame(columns=[
                "fecha", "evento_festivo", "condicion_clima", "ventas_totales"
            ])

        ventas_df = pd.DataFrame(ventas_data)
        detalles_df = pd.DataFrame(detalles_data)
        if detalles_df.empty:
            detalles_df = pd.DataFrame(columns=[
                "id_ventafk", "cantidad", "precio", "descuento"
            ])

        detalles_df["id_ventafk"] = pd.to_numeric(detalles_df["id_ventafk"], errors="coerce")
        detalles_df["cantidad"] = pd.to_numeric(detalles_df["cantidad"], errors="coerce").fillna(0)
        detalles_df["precio"] = pd.to_numeric(detalles_df["precio"], errors="coerce").fillna(0)
        detalles_df["descuento"] = pd.to_numeric(detalles_df["descuento"], errors="coerce").fillna(0)

        detalles_agrupados = (
            detalles_df.assign(
                importe=(detalles_df["cantidad"] * detalles_df["precio"] - detalles_df["descuento"])
            )
            .groupby("id_ventafk", as_index=False)["importe"].sum()
        )
        ventas_df = ventas_df.merge(
            detalles_agrupados,
            left_on="id",
            right_on="id_ventafk",
            how="left",
        )
        ventas_df["importe"] = ventas_df["importe"].fillna(0)

        ventas_df["fecha"] = pd.to_datetime(ventas_df["fecha"], utc=True)
        ventas_df["fecha"] = ventas_df["fecha"].dt.tz_convert(None)
        historial = (
            ventas_df.groupby(ventas_df["fecha"].dt.normalize(), as_index=False)["importe"].sum()
            .rename(columns={"fecha": "fecha", "importe": "ventas_totales"})
        )
        historial["fecha"] = pd.to_datetime(historial["fecha"])

        ventas_df["evento_festivo"] = ventas_df.get("evento_festivo", False).fillna(False).astype(bool)
        ventas_df["condicion_clima"] = ventas_df.get("clima", pd.Series("desconocido", index=ventas_df.index)).fillna("desconocido")
        ventas_df["fecha"] = ventas_df["fecha"].dt.normalize()

        ventas_con_feature = ventas_df[["id", "fecha", "evento_festivo", "condicion_clima"]]
        historial = historial.merge(
            ventas_con_feature.groupby("fecha", as_index=False).first(),
            on="fecha",
            how="left",
        )
        historial["evento_festivo"] = historial["evento_festivo"].fillna(False).astype(bool)
        historial["condicion_clima"] = historial["condicion_clima"].fillna("desconocido")

        if limite is not None and limite > 0:
            historial = historial.tail(limite)
        return historial

    def guardarModelo(self, modelo_payload: dict[str, Any], path: str | None = None) -> str:
        if path is not None:
            try:
                return str(self.adapter.guardar_modelo_local(modelo_payload, path))
            except Exception:
                pass

        settings = get_settings()
        try:
            self.adapter.guardar_modelo_remoto(modelo_payload)
        except Exception:
            pass
        return settings.SUPABASE_STORAGE_OBJECT_VENTAS_MODEL

    def cargarModelo(self, path: str | None = None) -> dict[str, Any]:
        return self.adapter._load_model(path)

    def obtenerPrediccionVentas(self, datos_entrada: dict[str, Any]) -> list[float]:
        return self.adapter.obtenerPrediccionVentas(datos_entrada)
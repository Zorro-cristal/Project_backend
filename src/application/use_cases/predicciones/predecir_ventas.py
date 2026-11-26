from __future__ import annotations

from datetime import datetime, timedelta
from typing import Any, Iterable

import pandas as pd

from src.domain.repositories.prediccion_ventas_repository import PrediccionVentasRepository
from src.infraestructura.adapters.externals.openmeteo import obtenerInformacionClimatica

LATITUD_EMPRESA = -25.801843
LONGITUD_EMPRESA = -56.437743


def _normalize_clima_value(value: Any) -> str:
    if value is None or pd.isna(value):
        return "desconocido"
    normalized = str(value).strip().lower()
    normalized = "_".join(normalized.split())
    return normalized or "desconocido"


def _is_fin_de_mes(fecha: pd.Timestamp) -> bool:
    return (fecha + timedelta(days=1)).month != fecha.month


def build_feature_frame(historial: pd.DataFrame, target_column: str | None = None) -> pd.DataFrame:
    if historial.empty:
        raise ValueError("No hay datos de historial para construir features.")
    data = historial.copy()
    if "fecha" not in data.columns:
        raise ValueError("El DataFrame debe incluir la columna 'fecha'.")

    data["fecha"] = pd.to_datetime(data["fecha"], utc=True).dt.tz_convert(None)
    data = data.sort_values("fecha").reset_index(drop=True)
    if "evento_festivo" not in data.columns:
        data["evento_festivo"] = False
    if "condicion_clima" not in data.columns:
        data["condicion_clima"] = data["clima"] if "clima" in data.columns else "desconocido"

    data["evento_festivo"] = data["evento_festivo"].fillna(False).astype(bool)
    data["condicion_clima"] = data["condicion_clima"].fillna("desconocido").apply(_normalize_clima_value)

    features = pd.DataFrame({
        "dia_semana": data["fecha"].dt.dayofweek,
        "mes": data["fecha"].dt.month,
        "fin_de_semana": data["fecha"].dt.dayofweek.isin([5, 6]).astype(bool),
        "fin_de_mes": data["fecha"].apply(_is_fin_de_mes).astype(bool),
        "evento_festivo": data["evento_festivo"].astype(bool),
        "cercania_pago": data["fecha"].apply(lambda fecha: fecha.day >= 25 or fecha.day <= 5).astype(bool),
    })
    features = pd.concat([
        features,
        pd.get_dummies(data["condicion_clima"], prefix="clima", dtype=int),
    ], axis=1)

    for column in ("temperatura", "humedad", "velocidad_viento", "lluvia", "precipitaciones"):
        if column in data.columns:
            features[column] = pd.to_numeric(data[column], errors="coerce").fillna(0)
    if target_column and target_column in data.columns:
        features[target_column] = data[target_column].astype(float)
    return features


def _estimate_product_breakdown(ventas_previstas: float) -> list[dict[str, Any]]:
    if ventas_previstas <= 0:
        return [
            {"categoria": "Platos Principales", "cantidad_estimada": 0},
            {"categoria": "Bebidas", "cantidad_estimada": 0},
            {"categoria": "Postres", "cantidad_estimada": 0},
        ]
    return [
        {"categoria": "Platos Principales", "cantidad_estimada": int(round(ventas_previstas / 6000))},
        {"categoria": "Bebidas", "cantidad_estimada": int(round(ventas_previstas / 3500))},
        {"categoria": "Postres", "cantidad_estimada": int(round(ventas_previstas / 12000))},
    ]


class PredecirVentasUseCase:
    def __init__(self, repository: PrediccionVentasRepository):
        self.repository = repository

    def ejecutar(
        self,
        fecha_inicio: str | datetime,
        fecha_fin: str | datetime,
        dias_festivos: Iterable[str] | None = None,
        weather_forecast_by_date: dict[str, dict[str, Any]] | None = None,
        ventas_previstas_por_fecha: dict[str, float] | None = None,
    ) -> dict[str, Any]:
        inicio = pd.to_datetime(fecha_inicio).normalize()
        fin = pd.to_datetime(fecha_fin).normalize()
        if inicio > fin:
            raise ValueError("La fecha de inicio no puede ser posterior a la fecha de fin.")

        festivos = {pd.to_datetime(item).normalize().date().isoformat() for item in (dias_festivos or [])}
        weather = weather_forecast_by_date
        if weather is None:
            clima = obtenerInformacionClimatica(
                LATITUD_EMPRESA,
                LONGITUD_EMPRESA,
                ["weather_code", "temperature_2m", "relative_humidity_2m"],
            )
            fallback = {
                "temperatura_max": float(clima.get("temperatura", 0)) if clima else 0.0,
                "humedad": int(clima.get("humedad", 0)) if clima else 0,
                "condicion_clima": str(clima.get("clima", "desconocido")) if clima else "desconocido",
                "velocidad_viento": float(clima.get("velocidad_viento", 0)) if clima else 0.0,
                "lluvia": float(clima.get("lluvia", 0)) if clima else 0.0,
                "precipitaciones": float(clima.get("precipitaciones", 0)) if clima else 0.0,
                "probabilidad_precipitaciones": float(clima.get("probabilidad_precipitaciones", 0)) if clima else 0.0,
            }
            weather = {}
            current = inicio
            while current <= fin:
                weather[current.strftime("%Y-%m-%d")] = dict(fallback)
                current += timedelta(days=1)

        rows: list[dict[str, Any]] = []
        current = inicio
        while current <= fin:
            fecha = current.strftime("%Y-%m-%d")
            clima = weather.get(fecha, {
                "temperatura_max": 0.0,
                "humedad": 0,
                "condicion_clima": "desconocido",
                "velocidad_viento": 0.0,
                "lluvia": 0.0,
                "precipitaciones": 0.0,
                "probabilidad_precipitaciones": 0.0,
            })

            if ventas_previstas_por_fecha is None:
                forecast_row = [{
                    "fecha": fecha,
                    "evento_festivo": fecha in festivos,
                    "condicion_clima": _normalize_clima_value(clima.get("condicion_clima", "desconocido")),
                    "temperatura": clima.get("temperatura_max", 0.0),
                    "humedad": clima.get("humedad", 0),
                    "velocidad_viento": clima.get("velocidad_viento", 0.0),
                    "lluvia": clima.get("lluvia", 0.0),
                    "precipitaciones": clima.get("precipitaciones", 0.0),
                }]
                features = build_feature_frame(pd.DataFrame(forecast_row))
                predicted = self.repository.obtenerPrediccionVentas({"features": features.to_dict("records")})
                ventas_previstas = float(predicted[0]) if predicted else 0.0
            else:
                ventas_previstas = float(ventas_previstas_por_fecha.get(fecha, 0.0))

            rows.append({
                "fecha": fecha,
                "evento_festivo": fecha in festivos,
                "datos_meteorologicos": {
                    "temperatura_max": clima.get("temperatura_max", 0.0),
                    "humedad": clima.get("humedad", 0),
                    "condicion_clima": clima.get("condicion_clima", "desconocido"),
                    "velocidad_viento": clima.get("velocidad_viento", 0.0),
                    "lluvia": clima.get("lluvia", 0.0),
                    "precipitaciones": clima.get("precipitaciones", 0.0),
                    "probabilidad_precipitaciones": clima.get("probabilidad_precipitaciones", 0.0),
                },
                "ventas_previstas": round(ventas_previstas, 2),
                "monto_a_recaudar_estimado": round(ventas_previstas, 2),
                "prevision_productos": _estimate_product_breakdown(ventas_previstas),
            })
            current += timedelta(days=1)

        return {
            "success": True,
            "message": rows,
            "meta": {
                "modelo": "RandomForestRegressor",
                "rango": {
                    "fecha_inicio": inicio.strftime("%Y-%m-%d"),
                    "fecha_fin": fin.strftime("%Y-%m-%d"),
                },
            },
        }

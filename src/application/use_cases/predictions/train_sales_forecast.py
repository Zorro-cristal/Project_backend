from __future__ import annotations

from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error

from src.domain.repositories.prediccion_ventas_repository import \
    PrediccionVentasRepository

MODEL_DIR = Path(__file__).resolve().parents[3] / "src" / "ml" / "ventas_prediccion"
MODEL_PATH = MODEL_DIR / "ventas_model.joblib"

WEATHER_API_KEY = "4b2f4f5d78c0d6e5d2b9f41fed90393f"
WEATHER_API_URL = "https://api.openweathermap.org/data/2.5/forecast"
LATITUD_EMPRESA = -25.801843
LONGITUD_EMPRESA = -56.437743

def _normalize_clima_value(value: Any) -> str:
    """Normaliza el nombre de la condición climática para usarlo como feature."""
    if value is None or pd.isna(value):
        return "desconocido"

    normalized = str(value).strip().lower()
    normalized = "_".join(normalized.split())
    return normalized or "desconocido"

def _is_cercania_pago(fecha: pd.Timestamp) -> bool:
    """Marca fechas cercanas al pago, entre el 25 del mes y el 5 del siguiente."""
    day = fecha.day
    return day >= 25 or day <= 5

def _is_fin_de_mes(fecha: pd.Timestamp) -> bool:
    """Indica si la fecha es el último día del mes o el día anterior."""
    next_day = fecha + timedelta(days=1)
    return next_day.month != fecha.month

def build_feature_frame(
    historial: pd.DataFrame,
    target_column: str | None = "ventas_totales",
) -> pd.DataFrame:
    """Construye el conjunto de features con ingeniería de características."""
    if historial.empty:
        raise ValueError("No hay datos de historial para construir features.")

    data = historial.copy()
    if "fecha" not in data.columns:
        raise ValueError("El DataFrame debe incluir la columna 'fecha'.")

    data["fecha"] = pd.to_datetime(data["fecha"], utc=True)
    data["fecha"] = data["fecha"].dt.tz_convert(None)
    data = data.sort_values("fecha").reset_index(drop=True)

    if "evento_festivo" not in data.columns:
        if "clima" in data.columns:
            data["condicion_clima"] = data["clima"]
        else:
            data["condicion_clima"] = "desconocido"

    data["evento_festivo"] = data["evento_festivo"].fillna(False).astype(bool)
    data["condicion_clima"] = data["condicion_clima"].fillna("desconocido")
    data["condicion_clima"] = data["condicion_clima"].apply(_normalize_clima_value)

    features = pd.DataFrame({
        "dia_semana": data["fecha"].dt.dayofweek,
        "mes": data["fecha"].dt.month,
        "fin_de_semana": data["fecha"].dt.dayofweek.isin([5, 6]).astype(bool),
        "fin_de_mes": data["fecha"].apply(_is_fin_de_mes).astype(bool),
        "evento_festivo": data["evento_festivo"].astype(bool),
        "cercania_pago": data["fecha"].apply(_is_cercania_pago).astype(bool),
    })

    clima_dummies = pd.get_dummies(
        data["condicion_clima"],
        prefix="clima",
        dtype=int,
    )
    features = pd.concat([features, clima_dummies], axis=1)

    for column in ["temperatura", "humedad", "velocidad_viento", "lluvia", "precipitaciones"]:
        if column in data.columns:
            features[column] = pd.to_numeric(data[column], errors="coerce").fillna(0)

    if target_column and target_column in data.columns:
        features[target_column] = data[target_column].astype(float)

    return features

def train_sales_forecast_model(historial: pd.DataFrame) -> Any:
    """Entrena un modelo de regresión con las features ingenierizadas."""
    feature_frame = build_feature_frame(historial, target_column="ventas_totales")

    X = feature_frame.drop(columns=["ventas_totales"])
    y = feature_frame["ventas_totales"]

    model = RandomForestRegressor(n_estimators=100, random_state=42)
    model.fit(X, y)
    return model

class TrainSalesForecastUseCase:
    def __init__(self, repository: PrediccionVentasRepository):
        self.repository = repository

    def ejecutar(
        self,
        limite: int | None = None,
        path: Path | str | None = None,
    ) -> dict[str, Any]:
        historial = self.repository.obtenerHistorialVentas(limite=limite)
        if historial.empty or len(historial) < 2:
            raise ValueError(
                "Se necesitan al menos 2 días de historial para entrenar el modelo."
            )

        feature_frame = build_feature_frame(
            historial,
            target_column="ventas_totales",
        )
        model = train_sales_forecast_model(historial)
        feature_columns = list(feature_frame.drop(columns=["ventas_totales"]).columns)

        payload = {
            "model": model,
            "feature_columns": feature_columns,
            "created_at": datetime.now(timezone.utc).isoformat(),
        }
        storage_object = self.repository.guardarModelo(payload, str(path) if path else None)

        predictions = model.predict(feature_frame.drop(columns=["ventas_totales"]))
        mae = float(mean_absolute_error(feature_frame["ventas_totales"], predictions))

        return {
            "message": "Modelo entrenado correctamente",
            "storage_object": storage_object,
            "model_path": str(path) if path else None,
            "rows_used": int(len(historial)),
            "mae": round(mae, 4),
        }


def train_and_save_sales_forecast_model(
    limite: int | None = None,
    path: Path | str | None = None,
) -> dict[str, Any]:
    """Entry point mantenido para scripts y endpoints existentes."""
    from src.infraestructura.adapters.prediccion_ventas_adapter import \
        PrediccionVentasAdapter
    from src.infraestructura.repositories.prediccion_ventas_repository import \
        PrediccionVentasRepositoryImpl

    repository = PrediccionVentasRepositoryImpl(PrediccionVentasAdapter())
    return TrainSalesForecastUseCase(repository).ejecutar(limite=limite, path=path)

from __future__ import annotations

from datetime import date, datetime, timezone
from typing import Any

import pandas as pd
from sklearn.linear_model import LinearRegression

from src.domain.repositories.prediccion_mesas_repository import PrediccionMesasRepository


def _normalizar_local(local: str | int | None) -> str:
    if local is None:
        return "general"
    texto = str(local).strip().lower()
    return texto or "general"


def _coincide_local(registro: dict[str, Any], local_key: str) -> bool:
    for campo in ("local", "nombre_local", "nombre", "id_localfk", "local_id"):
        valor = registro.get(campo)
        if valor is not None and str(valor).strip().lower() == local_key:
            return True
    return False


def _parsear_ocupacion(valor: Any) -> int:
    if valor is None or pd.isna(valor):
        return 0
    if isinstance(valor, (int, float)):
        return int(valor)
    if hasattr(valor, "hour"):
        return int(valor.hour * 60 + valor.minute + valor.second / 60)
    partes = str(valor).strip().split(":")
    if len(partes) < 2:
        return 0
    try:
        horas = int(partes[0])
        minutos = int(partes[1])
        segundos = int(partes[2]) if len(partes) > 2 else 0
        return horas * 60 + minutos + int(segundos / 60)
    except (TypeError, ValueError):
        return 0


def _extraer_fecha(valor: Any) -> date | None:
    if valor is None or pd.isna(valor):
        return None
    if isinstance(valor, date) and not isinstance(valor, datetime):
        return valor
    if isinstance(valor, datetime):
        return valor.date()
    try:
        return pd.to_datetime(valor).date()
    except Exception:
        return None


def _es_fin_de_semana(fecha: date) -> bool:
    return fecha.weekday() >= 5


class EntrenarPrediccionMesasUseCase:
    def __init__(self, repository: PrediccionMesasRepository):
        self.repository = repository

    def ejecutar(self, local: str | int | None = None) -> dict[str, Any]:
        local_key = _normalizar_local(local)
        registros = self.repository.obtenerDatosEntrenamiento().to_dict("records")
        if local is not None:
            registros = [registro for registro in registros if _coincide_local(registro, local_key)]

        if len(registros) < 10:
            raise ValueError("Se necesitan al menos 10 registros para entrenar el modelo.")

        datos = pd.DataFrame(registros)
        datos = datos[["fecha", "ocupacion", "cantidad_personas"]].copy()
        datos = datos.dropna(subset=["fecha", "ocupacion", "cantidad_personas"])

        if len(datos) < 10:
            raise ValueError("Se necesitan al menos 10 registros válidos para entrenar el modelo.")

        datos["cantidad_personas"] = pd.to_numeric(datos["cantidad_personas"], errors="coerce").fillna(0).astype(int)
        datos["tiempo_ocupacion_minutos"] = datos["ocupacion"].apply(_parsear_ocupacion)
        datos["es_fin_de_semana"] = datos["fecha"].apply(_extraer_fecha).apply(
            lambda fecha: int(_es_fin_de_semana(fecha)) if fecha is not None else 0
        )

        modelo = LinearRegression()
        modelo.fit(
            datos[["cantidad_personas", "es_fin_de_semana"]],
            datos["tiempo_ocupacion_minutos"],
        )

        payload = {
            "model_by_local": {local_key: modelo},
            "feature_columns": ["cantidad_personas", "es_fin_de_semana"],
            "created_at": datetime.now(timezone.utc).isoformat(),
        }
        self.repository.guardarModelo(payload)

        return {
            "mensaje": "Modelo entrenado correctamente",
            "registros_usados": int(len(datos)),
            "local": local_key,
        }

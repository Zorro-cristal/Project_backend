from __future__ import annotations

import calendar
from datetime import date
from typing import Any

from src.domain.repositories.prediccion_mesas_repository import PrediccionMesasRepository


def _normalizar_local(local: str | int | None) -> str:
    if local is None:
        return "general"
    texto = str(local).strip().lower()
    return texto or "general"


def _es_fin_de_semana(fecha: date) -> bool:
    return fecha.weekday() >= 5


def _es_fin_de_mes(fecha: date) -> bool:
    ultimo_dia = calendar.monthrange(fecha.year, fecha.month)[1]
    return fecha.day >= ultimo_dia - 1


class PredecirTiempoOcupacionUseCase:
    def __init__(self, repository: PrediccionMesasRepository):
        self.repository = repository

    def ejecutar(
        self,
        cantidad_personas: int,
        local: str | int | None = None,
        es_dia_festivo: bool = False,
    ) -> dict[str, Any]:
        if cantidad_personas < 0:
            raise ValueError("cantidad_personas debe ser mayor o igual a 0.")

        local_key = _normalizar_local(local)
        fecha_hoy = date.today()
        es_fin_de_semana = _es_fin_de_semana(fecha_hoy)

        tiempo_estimado = self.repository.obtenerPrediccionMesas({
            "payload": self.repository.cargarModelo(),
            "cantidad_personas": cantidad_personas,
            "local_key": local_key,
            "es_fin_de_semana": es_fin_de_semana,
        })
        if tiempo_estimado is not None:
            return {
                "tiempo_estimado_minutos": tiempo_estimado,
                "metodo": "modelo_regresion",
                "local": local_key,
            }

        tiempo_estimado = 30 + (15 * cantidad_personas)
        if es_fin_de_semana:
            tiempo_estimado += 15
        if _es_fin_de_mes(fecha_hoy):
            tiempo_estimado += 10
        if es_dia_festivo:
            tiempo_estimado += 10

        return {
            "tiempo_estimado_minutos": tiempo_estimado,
            "metodo": "formula_teorica",
            "local": local_key,
        }

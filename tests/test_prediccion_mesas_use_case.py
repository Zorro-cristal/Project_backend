import calendar
from datetime import date

import pandas as pd
import pytest

from src.application.use_cases.predicciones.entrenar_prediccion_mesas import EntrenarPrediccionMesasUseCase
from src.application.use_cases.predicciones.predecir_tiempo_ocupacion import PredecirTiempoOcupacionUseCase


class DummyMesasRepository:
    def __init__(self, datos: pd.DataFrame | None = None, modelo: dict | None = None):
        self.datos = datos if datos is not None else pd.DataFrame()
        self.modelo = modelo

    def obtenerDatosEntrenamiento(self) -> pd.DataFrame:
        return self.datos

    def guardarModelo(self, payload: dict) -> None:
        self.modelo = payload

    def cargarModelo(self) -> dict | None:
        return self.modelo

    def obtenerPrediccionMesas(self, datos: dict) -> int | None:
        return None


def test_entrenar_modelo_aborta_con_menos_de_10_registros() -> None:
    use_case = EntrenarPrediccionMesasUseCase(DummyMesasRepository())

    with pytest.raises(ValueError, match="al menos 10"):
        use_case.ejecutar()


def test_predecir_tiempo_usa_formula_teorica_si_no_hay_modelo() -> None:
    resultado = PredecirTiempoOcupacionUseCase(DummyMesasRepository()).ejecutar(
        4,
        "local-1",
        True,
    )

    today = date.today()
    esperado = 30 + (15 * 4)
    if today.weekday() >= 5:
        esperado += 15
    if today.day >= calendar.monthrange(today.year, today.month)[1] - 1:
        esperado += 10
    esperado += 10

    assert resultado["tiempo_estimado_minutos"] == esperado
    assert resultado["metodo"] == "formula_teorica"

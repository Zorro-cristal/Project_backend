from abc import ABC, abstractmethod
from typing import Any

import pandas as pd


class PrediccionMesasRepository(ABC):
    @abstractmethod
    def obtenerDatosEntrenamiento(self) -> pd.DataFrame:
        raise NotImplementedError

    @abstractmethod
    def guardarModelo(self, payload: dict[str, Any]) -> None:
        raise NotImplementedError

    @abstractmethod
    def cargarModelo(self) -> dict[str, Any] | None:
        raise NotImplementedError

    @abstractmethod
    def obtenerPrediccionMesas(self, datos_entrada: dict[str, Any]) -> int | None:
        raise NotImplementedError
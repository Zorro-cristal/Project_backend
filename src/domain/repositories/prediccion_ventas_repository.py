from abc import ABC, abstractmethod
from typing import Any

import pandas as pd


class PrediccionVentasRepository(ABC):
    @abstractmethod
    def obtenerHistorialVentas(self, limite: int | None = None) -> pd.DataFrame:
        """Obtiene el historial de ventas desde la fuente de datos."""
        raise NotImplementedError

    @abstractmethod
    def guardarModelo(self, modelo_payload: dict[str, Any], path: str | None = None) -> str:
        """Guarda el modelo entrenado en el almacenamiento persistente."""
        raise NotImplementedError

    @abstractmethod
    def cargarModelo(self, path: str | None = None) -> dict[str, Any]:
        """Carga un modelo desde el almacenamiento persistente."""
        raise NotImplementedError
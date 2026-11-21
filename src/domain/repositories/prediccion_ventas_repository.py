from abc import ABC, abstractmethod
from typing import Any


class PrediccionVentasRepository(ABC):
    @abstractmethod
    def obtenerPrediccionVentas(self, datos_entrada: dict[str, Any]) -> list[float]:
        raise NotImplementedError
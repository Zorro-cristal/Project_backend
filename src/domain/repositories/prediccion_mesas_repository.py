from abc import ABC, abstractmethod
from typing import Any


class PrediccionMesasRepository(ABC):
    @abstractmethod
    def obtenerPrediccionMesas(self, datos_entrada: dict[str, Any]) -> int | None:
        raise NotImplementedError
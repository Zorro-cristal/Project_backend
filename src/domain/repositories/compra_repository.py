from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional


class CompraRepository(ABC):
    @abstractmethod
    async def crear(self, data: dict) -> dict:
        pass

    @abstractmethod
    async def obtener_por_id(self, id: int) -> Optional[dict]:
        pass

    @abstractmethod
    async def listar(
        self,
        filtros: Optional[Dict[str, Any]] = None,
        columnas: str = '*',
        joins: Optional[List[Dict[str, Any]]] = None,
        limite: int = 100,
        offset: int = 0,
    ) -> List[dict]:
        pass

class DetalleCompraRepository(ABC):
    @abstractmethod
    def create(self, data: dict) -> dict:
        pass

    @abstractmethod
    def get_by_id(self, id: str) -> Optional[dict]:
        pass

    @abstractmethod
    def list_all(self) -> List[dict]:
        pass

class PrecioRepository(ABC):
    @abstractmethod
    def create(self, data: dict) -> dict:
        pass

    @abstractmethod
    def get_by_id(self, id: str) -> Optional[dict]:
        pass

    @abstractmethod
    def list_all(self) -> List[dict]:
        pass

class IngredienteRepository(ABC):
    @abstractmethod
    def create(self, data: dict) -> dict:
        pass

    @abstractmethod
    def get_by_id(self, id: str) -> Optional[dict]:
        pass

    @abstractmethod
    def list_all(self) -> List[dict]:
        pass

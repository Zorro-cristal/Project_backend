from abc import ABC, abstractmethod
from datetime import datetime
from typing import List, Optional


class CompraRepository(ABC):
    @abstractmethod
    def create(self, data: dict) -> dict:
        pass

    @abstractmethod
    def get_by_id(self, id: str) -> Optional[dict]:
        pass

    @abstractmethod
    def list_all(self, filtros: Optional[Dict[str, Any]] = None, columnas: str = '*', joins: Optional[List[Dict[str, Any]]] = None, limite: int = 100, offset: int = 0) -> List[dict]:
        pass
    @abstractmethod
    def create(self, data: dict) -> dict:
        pass

    @abstractmethod
    def get_by_id(self, id: str) -> Optional[dict]:
        pass

    @abstractmethod
    def list_all(self) -> List[dict]:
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

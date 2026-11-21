from abc import ABC, abstractmethod
from typing import List, Optional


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

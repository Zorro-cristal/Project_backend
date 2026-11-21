from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional

from src.domain.entities.cliente import Cliente


class ClienteRepository(ABC):
    @abstractmethod
    async def obtener_por_id(self, id: int) -> Optional[Cliente]:
        pass

    @abstractmethod
    async def obtener_por_filtros(
        self, 
        filtros: Optional[Dict[str, Any]] = None, 
        limite: Optional[int] = 100, 
        offset: Optional[int] = 0
    ) -> List[Cliente]:
        pass

    @abstractmethod
    async def guardar(self, cliente: Cliente) -> Cliente:
        pass

    @abstractmethod
    async def actualizar(self, id: int, datos: Dict[str, Any]) -> Optional[Cliente]:
        pass

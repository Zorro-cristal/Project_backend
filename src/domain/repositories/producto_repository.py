from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional

from src.domain.entities.producto import Producto


class ProductoRepository(ABC):
    @abstractmethod
    async def obtener_por_filtros(
        self, 
        filtros: Optional[Dict[str, Any]] = None, 
        limite: Optional[int] = 100, 
        offset: Optional[int] = 0, 
        columnas: str = "*"
    ) -> List[Producto]:
        pass

    @abstractmethod
    async def obtener_por_id(self, id: int) -> Optional[Producto]:
        pass

    @abstractmethod
    async def obtener_detalles_por_producto(self, producto_id: int) -> List[Dict[str, Any]]:
        pass

    @abstractmethod
    async def guardar(self, producto: Producto) -> Producto:
        pass

    @abstractmethod
    async def actualizar(self, id: int, datos: Dict[str, Any]) -> Optional[Producto]:
        pass

from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional

from src.domain.entities.permiso import Permiso


class PermisoRepository(ABC):
    @abstractmethod
    async def obtener_por_id(self, id: int) -> Optional[Permiso]:
        pass

    @abstractmethod
    async def obtener_por_filtros(
        self, 
        filtros: Optional[Dict[str, Any]] = None, 
        limite: Optional[int] = 100, 
        offset: Optional[int] = 0
    ) -> List[Permiso]:
        pass

    @abstractmethod
    async def guardar(self, permiso: Permiso) -> Permiso:
        pass

    @abstractmethod
    async def actualizar(self, id: int, datos: Dict[str, Any]) -> Optional[Permiso]:
        pass

    @abstractmethod
    async def tiene_permiso(self, id_rolfk: int, modulo: str, accion: str) -> bool:
        pass
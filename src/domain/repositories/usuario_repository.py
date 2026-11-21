from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional

from src.domain.entities.usuario import Usuario


class UsuarioRepository(ABC):
    @abstractmethod
    async def obtener_por_id(self, id: int) -> Optional[Usuario]:
        pass

    @abstractmethod
    async def obtener_por_filtros(
        self, 
        filtros: Optional[Dict[str, Any]] = None, 
        limite: Optional[int] = 100, 
        offset: Optional[int] = 0
    ) -> List[Usuario]:
        pass

    @abstractmethod
    async def guardar(self, usuario: Usuario) -> Usuario:
        pass

    @abstractmethod
    async def actualizar(self, id: int, datos: Dict[str, Any]) -> Optional[Usuario]:
        pass

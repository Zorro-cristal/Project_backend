from typing import Any, Dict, List, Optional

from src.domain.entities.venta import Venta
from src.domain.repositories.venta_repository import VentaRepository


class ObtenerVentaUseCase:
    def __init__(self, venta_repository: VentaRepository):
        self.venta_repository = venta_repository

    async def ejecutar(self, id: int) -> Optional[Venta]:
        return await self.venta_repository.obtener_por_id(id)


class ObtenerVentasUseCase:
    def __init__(self, venta_repository: VentaRepository):
        self.venta_repository = venta_repository

    async def ejecutar(self, filtros: Optional[Dict[str, Any]] = None, limite: int = 100, offset: int = 0) -> List[Venta]:
        return await self.venta_repository.obtener_por_filtros(filtros, limite, offset)

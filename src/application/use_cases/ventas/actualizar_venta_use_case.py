from typing import Any, Dict, Optional

from src.domain.entities.venta import Venta
from src.domain.repositories.venta_repository import VentaRepository


class ActualizarVentaUseCase:
    def __init__(self, venta_repository: VentaRepository):
        self.venta_repository = venta_repository

    async def ejecutar(self, id: int, datos: Dict[str, Any]) -> Optional[Venta]:
        # Aquí se puede añadir lógica de validación específica para actualizaciones
        # por ejemplo, verificar si la venta está en un estado que permita edición.
        return await self.venta_repository.actualizar(id, datos)

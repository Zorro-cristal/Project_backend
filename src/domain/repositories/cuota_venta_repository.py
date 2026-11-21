from abc import ABC, abstractmethod
from typing import Any


class CuotaVentaRepository(ABC):
    @abstractmethod
    async def obtenerCuotaVenta(
        self,
        filtros: dict[str, Any] | None = None,
        limite: int = 100,
        offset: int = 0,
        columnas: str = "*",
    ) -> list[dict[str, Any]]:
        raise NotImplementedError

    @abstractmethod
    async def obtenerCuotasPorVentaId(self, id_ventafk: int) -> list[dict[str, Any]]:
        raise NotImplementedError

    @abstractmethod
    async def actualizarCuotaVenta(
        self,
        datos: Any,
        id: int | None = None,
    ) -> dict[str, Any]:
        raise NotImplementedError
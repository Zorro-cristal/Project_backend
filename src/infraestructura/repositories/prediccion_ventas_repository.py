from typing import Any

from src.domain.repositories.prediccion_ventas_repository import PrediccionVentasRepository
from src.infraestructura.adapters.prediccion_ventas_adapter import PrediccionVentasAdapter


class PrediccionVentasRepositoryImpl(PrediccionVentasRepository):
    def __init__(self, adapter: PrediccionVentasAdapter | None = None):
        self.adapter = adapter or PrediccionVentasAdapter()

    def obtenerPrediccionVentas(self, datos_entrada: dict[str, Any]) -> list[float]:
        return self.adapter.obtenerPrediccionVentas(datos_entrada)
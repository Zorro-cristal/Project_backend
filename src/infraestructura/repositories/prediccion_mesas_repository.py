from typing import Any

from src.domain.repositories.prediccion_mesas_repository import PrediccionMesasRepository
from src.infraestructura.adapters.prediccion_mesas_adapter import PrediccionMesasAdapter


class PrediccionMesasRepositoryImpl(PrediccionMesasRepository):
    def __init__(self, adapter: PrediccionMesasAdapter | None = None):
        self.adapter = adapter or PrediccionMesasAdapter()

    def obtenerPrediccionMesas(self, datos_entrada: dict[str, Any]) -> int | None:
        return self.adapter.obtenerPrediccionMesas(datos_entrada)
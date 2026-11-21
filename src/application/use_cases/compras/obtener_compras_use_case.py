from typing import Any, Dict, List

from src.domain.repositories.compra_repository import CompraRepository


class ObtenerComprasUseCase:
    def __init__(self, compra_repo: CompraRepository):
        self.compra_repo = compra_repo

    async def execute(self, filtros: Dict[str, Any] = None, columnas: str = '*', joins: List[Dict[str, Any]] = None, limite: int = 100, offset: int = 0) -> List[Dict[str, Any]]:
        return await self.compra_repo.list_all(filtros=filtros, columnas=columnas, joins=joins, limite=limite, offset=offset)

    async def obtener_compra_solo(self, id: int, columnas: str = '*') -> Dict[str, Any]:
        compras = await self.compra_repo.get_by_id(id) # This needs to handle filters if needed, but let's keep it simple for now
        if not compras:
            return None
        if isinstance(compras, list):
            return compras[0] if compras else None
        return compras

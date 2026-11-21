from typing import Any, Dict

from src.domain.repositories.compra_repository import CompraRepository
from src.domain.repositories.detalle_compra_repository import \
    DetalleCompraRepository


class CrearCompraUseCase:
    def __init__(self, compra_repo: CompraRepository, detalle_repo: DetalleCompraRepository):
        self.compra_repo = compra_repo
        self.detalle_repo = detalle_repo

    async def execute(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        detalles = payload.pop('detalles', None)
        
        # Validar FKs si se proporcionan (Lógica de validación debería estar en el dominio o aquí como parte del flujo)
        if payload.get('id_localfk'):
            # Aquí iría la lógica de validación de existencia, 
            # pero por ahora mantendremos la estructura básica para migración
            pass
        
        if payload.get('id_proveedorfk'):
            pass

        # Crear la compra usando el puerto del repositorio
        compra = {**payload} # Simplificación para el ejemplo, debería usar una entidad de dominio
        resultado = await self.compra_repo.create(compra)
        
        id_compra = (resultado.get('id_compra') or resultado.get('id')) if resultado else None
        
        if detalles and id_compra:
            for det in detalles:
                det['id_comprafk'] = id_compra
                await self.detalle_repo.create(det)
                
        return resultado

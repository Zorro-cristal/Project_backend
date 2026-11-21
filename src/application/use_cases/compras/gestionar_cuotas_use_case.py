from typing import Any, Dict, List

from src.domain.repositories.cuota_compra_repository import \
    CuotaCompraRepository
from src.domain.services.cuota_calculation_service import \
    CuotaCalculationService


class GestionarCuotasUseCase:
    def __init__(self, cuota_repo: CuotaCompraRepository):
        self.cuota_repo = cuota_repo
        self.calculator = CuotaCalculationService()

    async def crear_cuotas_para_compra(self, cuota_base: Dict[str, Any]) -> List[Dict[str, Any]]:
        if not cuota_base.get('id_comprafk'):
            raise ValueError("crear_cuotas_para_compra: cuota_base.id_comprafk es requerido")

        if not cuota_base.get('total_cuotas') or int(cuota_base.get('total_cuotas', 0)) < 1:
            raise ValueError("crear_cuotas_para_compra: total_cuotas debe ser mayor a 0")

        if cuota_base.get('monto_cuota') is None:
            raise ValueError("crear_cuotas_para_compra: monto_cuota es requerido")

        if cuota_base.get('fecha_inicio') is None:
            raise ValueError("crear_cuotas_para_compra: fecha_inicio es requerido")

        # Use Domain Service for calculations
        fechas = self.calculator.calcular_fechas_cuotas(
            cuota_base['fecha_inicio'], 
            int(cuota_base['total_cuotas'])
        )
        
        monto_base = float(cuota_base['monto_cuota'])
        interes = int(cuota_base.get('interes', 0))
        descuento = float(cuota_base.get('descuento', 0))

        cuotas_creadas = []
        for fecha_cuota in fechas:
            monto_final = self.calculator.calcular_monto_cuota(monto_base, interes, descuento)

            cuota_data = {
                'estado': 1, # ESTADO_ACTIVO
                'monto': monto_final,
                'fecha': fecha_cuota.isoformat(),
                'descuento': descuento,
                'interes': interes,
                'id_comprafk': cuota_base['id_comprafk'],
                'id_usuariofk': cuota_base.get('id_usuariofk'),
            }

            # Using the repository method that matches the implementation found in infraestructura
            cuota = await self.cuota_repo.actualizarCuotaCompra(cuota_data)
            cuotas_creadas.append(cuota)

        return cuotas_creadas

    async def obtener_cuotas_por_compra(self, id_compra: int) -> List[Dict[str, Any]]:
        """Obtiene las cuotas de una compra ordenadas por fecha."""
        return await self.cuota_repo.obtenerCuotasPorCompraId(id_compra)

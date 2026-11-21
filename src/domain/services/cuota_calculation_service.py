from calendar import monthrange
from datetime import datetime, timezone
from typing import Any, Dict, List


class CuotaCalculationService:
    """Servicio de dominio para cálculos de cuotas."""
    
    @staticmethod
    def calcular_fechas_cuotas(fecha_inicio: datetime, total_cuotas: int) -> List[datetime]:
        fechas = []
        for i in range(total_cuotas):
            año = fecha_inicio.year
            mes = fecha_inicio.month + i
            año += (mes - 1) // 12
            mes = ((mes - 1) % 12) + 1
            dia = min(fecha_inicio.day, monthrange(año, mes)[1])
            fechas.append(datetime(año, mes, dia, tzinfo=timezone.utc))
        return fechas

    @staticmethod
    def calcular_monto_cuota(monto_base: float, interes: int, descuento: float) -> float:
        monto_final = monto_base
        if interes > 0:
            monto_final = monto_base * (1 + interes / 100)
        if descuento > 0:
            monto_final = monto_final - descuento
        return monto_final

    @staticmethod
    def calcular_cobertura_fifo(cuotas: List[Dict[str, Any]], total_pagado: float) -> List[Dict[str, Any]]:
        """Calcula la cobertura de cuotas basada en el saldo pagado acumulado (FIFO)."""
        saldo_pendiente = total_pagado
        coberturas = []
        
        # Filtrar solo cuotas activas para el cálculo
        cuotas_activas = [c for c in cuotas if c.get('estado') == 1]
        
        for cuota in cuotas_activas:
            monto_cuota = float(cuota.get('monto', 0))
            if saldo_pendiente >= monto_cuota:
                coberturas.append({**cuota, 'cubierto': True})
                saldo_pendiente -= monto_cuota
            else:
                # Pago parcial
                coberturas.append({**cuota, 'cubierto': False, 'monto_cubierto': saldo_pendiente})
                saldo_pendiente = 0
        
        return coberturas

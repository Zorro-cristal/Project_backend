from dataclasses import dataclass
from typing import Optional


@dataclass(frozen=True)
class Venta:
    id: Optional[int]
    fecha: str
    total_cuotas: int
    monto_entrega: float
    tipo_credito: int
    estado: int
    cod_num: str
    clima: int
    temperatura: int
    humedad: int
    velocidad_viento: float
    lluvia: float
    precipitaciones: float
    evento_festivo: int
    cantidad_personas: int
    ocupacion: str
    id_cliente: int
    id_cobrador: Optional[int]
    id_secuencias_venta: int
    fecha_creado: str
    actualizado_por: Optional[int]
    local: Optional[dict] = None
    vendedor: Optional[dict] = None
    monto_total: Optional[float] = None
    id_local: Optional[int] = None
    id_caja: Optional[int] = None

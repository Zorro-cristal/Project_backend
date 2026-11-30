from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict


class CuotaVentaRequest(BaseModel):
    id_ventafk: int
    nro_cuota: int
    monto: float
    fecha_pago: Optional[str] = None
    estado: int= 1
    descripcion: Optional[str]= None
    
    model_config = ConfigDict(validate_by_name=True)


class GenerarCuotasRequest(BaseModel):
    total_cuotas: int
    monto_cuota: float
    fecha_inicio: datetime
    id_vendedorfk: Optional[int] = None
    id_usuariofk: Optional[int] = None
    descuento: float = 0
    interes: int = 0

    model_config = ConfigDict(validate_by_name=True)


class CuotaVentaUpdateRequest(BaseModel):
    nro_cuota: Optional[int] = None
    monto: Optional[float] = None
    fecha_pago: Optional[str] = None
    estado: Optional[int] = None
    descripcion: Optional[str]= None

    model_config = ConfigDict(validate_by_name=True)
    fecha_pago: Optional[str] = None
    estado: Optional[int] = None
    descripcion: Optional[str]= None
    
    model_config = ConfigDict(validate_by_name=True)
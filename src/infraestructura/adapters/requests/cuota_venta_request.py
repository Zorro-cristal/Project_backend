from typing import Optional

from pydantic import BaseModel


class CuotaVentaRequest(BaseModel):
    id_ventafk: int
    nro_cuota: int
    monto: float
    fecha_pago: Optional[str] = None
    estado: int= 1
    descripcion: Optional[str]= None
    
    class Config:
        validate_by_name = True

class CuotaVentaUpdateRequest(BaseModel):
    nro_cuota: Optional[int] = None
    monto: Optional[float] = None
    fecha_pago: Optional[str] = None
    estado: Optional[int] = None
    descripcion: Optional[str]= None
    
    class Config:
        validate_by_name = True
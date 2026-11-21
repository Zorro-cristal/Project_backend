from typing import Optional

from pydantic import BaseModel


class CuotaCompraRequest(BaseModel):
    id_comprafk: int
    nro_cuota: int
    monto: float
    fecha_pago: Optional[str] = None
    estado: int= 1
    descripcion: Optional[str]= None
    
    class Config:
        validate_by_name = True

class CuotaCompraUpdateRequest(BaseModel):
    nro_cuota: Optional[int] = None
    monto: Optional[float] = None
    fecha_pago: Optional[str] = None
    estado: Optional[int] = None
    descripcion: Optional[str]= None
    
    class Config:
        validate_by_name = True
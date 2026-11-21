from typing import Optional

from pydantic import BaseModel


class DetalleProductoRequest(BaseModel):
    id_productofk: int
    cod_barra: str
    cantidad: float
    precio_unitario: float
    total: float
    
    class Config:
        validate_by_name = True

class DetalleProductoUpdateRequest(BaseModel):
    cantidad: Optional[float] = None
    precio_unitario: Optional[float] = None
    total: Optional[float] = None
    
    class Config:
        validate_by_name = True
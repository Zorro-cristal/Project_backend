from typing import Optional

from pydantic import BaseModel, ConfigDict


class DetalleProductoRequest(BaseModel):
    id_productofk: int
    cod_barra: str
    cantidad: float
    precio_unitario: float
    total: float
    
    model_config = ConfigDict(validate_by_name=True)


class DetalleProductoUpdateRequest(BaseModel):
    cantidad: Optional[float] = None
    precio_unitario: Optional[float] = None
    total: Optional[float] = None
    
    model_config = ConfigDict(validate_by_name=True)
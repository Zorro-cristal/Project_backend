from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class PrecioRequest(BaseModel):
    monto: int
    id_detalleproductofk: str
    valido_desde: datetime
    lunes: bool
    martes: bool
    miercoles: bool
    jueves: bool
    viernes: bool
    sabado: bool
    valido_hasta: Optional[datetime]= None
    
    model_config = ConfigDict(validate_by_name=True)

class PrecioUpdateRequest(BaseModel):
    monto: Optional[int] = None
    id_detalleproductofk: Optional[str] = None
    valido_desde: Optional[datetime] = None
    lunes: Optional[bool]= None
    martes: Optional[bool]= None
    miercoles: Optional[bool]= None
    jueves: Optional[bool]= None
    viernes: Optional[bool]= None
    sabado: Optional[bool]= None
    valido_hasta: Optional[datetime] = None
    
    model_config = ConfigDict(validate_by_name=True)
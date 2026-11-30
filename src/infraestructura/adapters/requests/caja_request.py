from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict

from src.infraestructura.adapters.requests.usuario_request import (
    UsuarioRequest, UsuarioUpdateRequest)


class CajaRequest(BaseModel):
    model_config = ConfigDict(validate_by_name=True)

    monto_apertura: float
    fecha_creado: datetime
    monto_cierre: Optional[float] = None
    fecha_cierre: Optional[datetime] = None
    id_usuariofk: Optional[int] = None
    usuario: Optional[UsuarioRequest] = None


class CajaUpdateRequest(BaseModel):
    model_config = ConfigDict(validate_by_name=True)

    monto_apertura: Optional[float] = None
    fecha_creado: Optional[datetime] = None
    monto_cierre: Optional[float] = None
    fecha_cierre: Optional[datetime] = None
    id_usuariofk: Optional[int] = None
    usuario: Optional[UsuarioUpdateRequest] = None
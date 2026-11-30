from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict


class RolRequest(BaseModel):
    nombre: str
    observacion: Optional[str] = None
    estado: int = 1
    fecha_creado: Optional[datetime] = None

    model_config = ConfigDict(validate_by_name=True)

class RolUpdateRequest(BaseModel):
    nombre: Optional[str] = None
    observacion: Optional[str] = None
    estado: Optional[int] = None
    fecha_creado: Optional[datetime] = None

    model_config = ConfigDict(validate_by_name=True)

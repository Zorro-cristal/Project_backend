from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class MarcaRequest(BaseModel):
    nombre: str
    estado: int = 1
    
    model_config = ConfigDict(validate_by_name=True)


class MarcaUpdateRequest(BaseModel):
    nombre: Optional[str] = None
    estado: Optional[int] = None

    model_config = ConfigDict(validate_by_name=True)
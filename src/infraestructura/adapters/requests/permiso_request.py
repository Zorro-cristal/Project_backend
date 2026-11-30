from typing import Optional

from pydantic import BaseModel, ConfigDict


class PermisoRequest(BaseModel):
    nombre: str

    model_config = ConfigDict(validate_by_name=True)


class PermisoUpdateRequest(BaseModel):
    nombre: Optional[str] = None

    model_config = ConfigDict(validate_by_name=True)


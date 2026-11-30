from typing import Optional

from pydantic import BaseModel, ConfigDict


class PersonaRequest(BaseModel):
    cedula: int
    nombres: str
    apellidos: str
    telefono: Optional[int] = None
    direccion: Optional[str] = None
    nacionalidad: Optional[str] = None

    model_config = ConfigDict(validate_by_name=True)


class PersonaUpdateRequest(BaseModel):
    id: Optional[int] = None
    cedula: Optional[int] = None
    nombres: Optional[str] = None
    apellidos: Optional[str] = None
    telefono: Optional[int] = None
    direccion: Optional[str] = None
    nacionalidad: Optional[str] = None

    model_config = ConfigDict(validate_by_name=True)

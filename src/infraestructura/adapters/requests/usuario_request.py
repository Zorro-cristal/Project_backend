from typing import Optional

from pydantic import AliasChoices, BaseModel, Field

from src.infraestructura.adapters.requests.persona_request import (PersonaRequest,
                                                         PersonaUpdateRequest)


class UsuarioRequest(BaseModel):
    alias: str
    contra: str
    estado: Optional[int] = 1
    id_rolfk: Optional[int] = None
    id_personafk: Optional[int] = None  # FK directa a persona existente
    personas: Optional[PersonaRequest] = None  # Objeto persona (se crea o actualiza si no existe)

    class Config:
        validate_by_name = True

class UsuarioUpdateRequest(BaseModel):
    alias: Optional[str] = None
    contra: Optional[str] = None
    estado: Optional[int] = None
    id_rolfk: Optional[int] = None
    id_personafk: Optional[int] = None  # FK directa a persona existente
    personas: Optional[PersonaUpdateRequest] = None

    class Config:
        validate_by_name = True

from dataclasses import dataclass
from typing import Optional


@dataclass(frozen=True)
class Usuario:
    id: Optional[int]
    contra: str
    alias: str
    estado: int
    fecha_creado: str
    id_rol: int
    id_persona: int
    actualizado_por: Optional[int]

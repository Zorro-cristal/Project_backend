from dataclasses import dataclass
from typing import Optional


@dataclass(frozen=True)
class Usuario:
    id: Optional[int]
    contra: str
    alias: str
    estado: int
    fecha_creado: str
    id_rolfk: int
    id_personafkfk: int
    actualizado_por: Optional[int]

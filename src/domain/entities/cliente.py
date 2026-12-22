from dataclasses import dataclass
from typing import Optional


@dataclass(frozen=True)
class Cliente:
    id: Optional[int]
    id_personafk: int
    ruc: Optional[int]
    razon_social: Optional[str]
    persona_fisica: int
    fecha_creado: str
    actualizado_por: Optional[int]
    personas: Optional[dict] = None

from dataclasses import dataclass
from typing import List, Optional


@dataclass(frozen=True)
class Producto:
    id: Optional[int]
    nombre: str
    descripcion: Optional[str]
    impuesto: int
    pesable: bool
    perecedero: bool
    costeo: int
    unidad_medida: str
    categoria_id: int
    marca_id: int
    estado: int = 1
    es_ingrediente: Optional[bool] = None
    es_comida: Optional[bool] = None
    actualizado_por: Optional[int] = None

from dataclasses import dataclass
from typing import Optional

from src.infraestructura.models.marca import Marca
from src.infraestructura.models.detalles_producto import detalles_producto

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
    id_marcafk: Optional[int] = None
    id_categoriafk: Optional[int] = None
    estado: int = 1
    es_ingrediente: Optional[bool] = None
    es_comida: Optional[bool] = None
    actualizado_por: Optional[int] = None
    marca: Optional[Marca] = None
    detalles_producto: Optional[detalles_producto] = None

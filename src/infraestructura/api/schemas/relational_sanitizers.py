from __future__ import annotations

from datetime import datetime
from typing import Any, Generic, List, Optional, TypeVar

from pydantic import BaseModel
from pydantic.config import ConfigDict

T = TypeVar("T")


class ExtraIgnoredModel(BaseModel):
    model_config = ConfigDict(extra="ignore")


class MessageEnvelope(ExtraIgnoredModel, Generic[T]):
    message: T


# ----------------------------
# Models usados como response_model en endpoints
# ----------------------------

class RolFull(ExtraIgnoredModel):
    id: Optional[int] = None
    nombre: Optional[str] = None
    observacion: Optional[str] = None
    estado: Optional[int] = None
    # Permisos activos (solo permiso.estado == 1) asociados al rol
    permisos: Optional[List[Any]] = None


class RolListResponse(MessageEnvelope[List[RolFull]]):
    pass

class RolSingleResponse(MessageEnvelope[RolFull]):
    pass


class UsuarioWithPersona(ExtraIgnoredModel):
    id: Optional[int] = None
    alias: Optional[str] = None
    estado: Optional[int] = None
    id_rolfk: Optional[int] = None
    id_personafk: Optional[int] = None
    # attach_related en usuario_service agrega el objeto bajo la clave "personas"
    personas: Optional[Any] = None


class UsuarioListResponse(MessageEnvelope[List[UsuarioWithPersona]]):
    pass


class LocalFull(ExtraIgnoredModel):
    id: Optional[int] = None
    nombre: Optional[str] = None
    estado: Optional[int] = None
    cod_num: Optional[str] = None
    direccion: Optional[str] = None
    telefono: Optional[str] = None
    latitud: Optional[float] = None
    longitud: Optional[float] = None

class MarcaInfo(ExtraIgnoredModel):
    id: Optional[int] = None
    nombre: Optional[str] = None
    estado: Optional[int] = None


class CategoriaInfo(ExtraIgnoredModel):
    id: Optional[int] = None
    nombre: Optional[str] = None
    descripcion: Optional[str] = None
    estado: Optional[int] = None


class ProductoWithDetallesProducto(ExtraIgnoredModel):
    id: Optional[int] = None
    nombre: Optional[str] = None
    descripcion: Optional[str] = None
    estado: Optional[int] = None
    impuesto: Optional[int] = None
    pesable: Optional[bool] = None
    perecedero: Optional[bool] = None
    costeo: Optional[int] = None
    unidad_medida: Optional[str] = None
    es_ingrediente: Optional[bool] = None
    es_comida: Optional[bool] = None

    # FK-only
    id_categoriafk: Optional[int] = None
    id_marcafk: Optional[int] = None

    # Marca data (resolved from id_marcafk via Supabase relationship)
    marca: Optional[MarcaInfo] = None
    categoria: Optional[CategoriaInfo] = None

    # Se incluye cuando include=detallesProducto
    detalles_producto: Optional[Any] = None
    precios: Optional[List[Any]] = None

class LocalListResponse(MessageEnvelope[List[LocalFull]]):
    pass


class VentaFKOnly(ExtraIgnoredModel):
    id: Optional[int] = None
    fecha: Optional[datetime] = None
    estado: Optional[int] = None
    evento_festivo: Optional[bool] = None
    tipo_credito: Optional[int] = None

    # FK-only (omit nested objects)
    id_clientefk: Optional[int] = None
    id_localfk: Optional[int] = None
    id_cajafk: Optional[int] = None
    local: Optional[Any] = None
    caja: Optional[Any] = None
    vendedor: Optional[Any] = None


class ProductoListResponse(MessageEnvelope[List[ProductoWithDetallesProducto]]):
    pass

class VentaListResponse(MessageEnvelope[List[VentaFKOnly]]):
    pass

class VentaSingleResponse(MessageEnvelope[VentaFKOnly]):
    pass
from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, ConfigDict, validator

from src.infraestructura.adapters.requests.caja_request import CajaRequest
from src.infraestructura.adapters.requests.detalle_compra_request import \
    DetalleCompraRequest
from src.infraestructura.adapters.requests.local_request import LocalRequest
from src.infraestructura.adapters.requests.proveedor_request import \
    ProveedorRequest


class CompraRequest(BaseModel):
    nro: Optional[str] = None
    id_localfk: int = None
    id_cajafk: Optional[int] = None
    fecha: datetime
    estado: Optional[int] = 1
    tipo_credito: Optional[int] = 1
    total_cuotas: Optional[int] = None
    # monto_entrega: adelanto pagado al momento de la compra (reduce la deuda que se reparte en cuotas)
    monto_entrega: Optional[float] = 0
    id_proveedorfk: Optional[int] = None
    local: Optional[LocalRequest] = None
    proveedor: Optional[ProveedorRequest] = None
    caja: Optional[CajaRequest] = None
    detalles: Optional[List[DetalleCompraRequest]] = None

    model_config = ConfigDict(validate_by_name=True)
    
class CompraUpdateRequest(BaseModel):
    nro: Optional[str] = None
    id_localfk: Optional[int] = None
    id_cajafk: Optional[int] = None
    fecha: Optional[datetime] = None
    estado: Optional[int] = None
    tipo_credito: Optional[int] = None
    total_cuotas: Optional[int] = None
    monto_entrega: Optional[float] = None
    id_proveedorfk: Optional[int] = None
    local: Optional[LocalRequest] = None
    proveedor: Optional[ProveedorRequest] = None
    caja: Optional[CajaRequest] = None
    detalles: Optional[List[DetalleCompraRequest]] = None

    model_config = ConfigDict(validate_by_name=True)
from typing import Optional

from pydantic import BaseModel, ConfigDict, field_validator

from src.infraestructura.adapters.requests.producto_request import \
    ProductoVentaRequest


# =============================================================================
# Modelo Base - Campos comunes
# =============================================================================
class DetalleVentaBase(BaseModel):
    """Base model con campos comunes."""
    precio: float
    descuento: Optional[float] = None
    id_detalleproductofk: Optional[str] = None
    id_ventafk: Optional[int] = None
    producto: Optional[ProductoVentaRequest] = None
    # subtotal se calcula en el servicio, no se recibe en entrada

    model_config = ConfigDict(validate_by_name=True)

    @field_validator("precio", mode="before")
    @classmethod
    def normalizar_precio(cls, precio):
        if isinstance(precio, list):
            if not precio or not isinstance(precio[0], dict) or precio[0].get("monto") is None:
                raise ValueError("El precio debe incluir un monto.")
            return precio[0]["monto"]
        return precio


# =============================================================================
# Modelos específicos
# =============================================================================

class DetalleVentaRequest(DetalleVentaBase):
    """Request para crear detalle de venta."""
    cantidad: int


class DetalleVentaUpdateRequest(DetalleVentaBase):
    """Request para actualizar detalle de venta - todos los campos opcionales."""
    cantidad: Optional[int] = None
    precio: Optional[float] = None

import pytest

from src.infraestructura.adapters.requests.venta_request import VentaBase


def _venta_payload(precio, incluir_costeo=False):
    producto = {
        "nombre": "Producto de prueba",
        "impuesto": 0,
        "pesable": False,
        "unidad_medida": "unidad",
        "id_categoriafk": 1,
        "id_marcafk": 1,
    }
    if incluir_costeo:
        producto["costeo"] = 1

    return {
        "fecha": "2026-12-24T12:00:00",
        "detalles_venta": [
            {"cantidad": 1, "precio": precio, "producto": producto}
        ],
    }


@pytest.mark.parametrize(
    ("precio_entrada", "precio_esperado"),
    [
        (12500, 12500),
        (12500.5, 12500.5),
        ([{"monto": 9800}], 9800),
    ],
)
def test_venta_usa_precio_del_detalle(precio_entrada, precio_esperado):
    venta = VentaBase.model_validate(_venta_payload(precio_entrada, incluir_costeo=True))
    detalle = venta.model_dump()["detalles_venta"][0]

    assert detalle["precio"] == precio_esperado
    assert "costeo" not in detalle["producto"]


@pytest.mark.parametrize("precio", [[], [{}], [{"monto": None}]])
def test_precio_lista_sin_monto_es_rechazado(precio):
    with pytest.raises(ValueError, match="precio debe incluir un monto"):
        VentaBase.model_validate(_venta_payload(precio))

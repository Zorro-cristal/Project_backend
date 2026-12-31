"""
Tests para el endpoint /stock - listado de inventario de stock
"""
import pytest
from fastapi.testclient import TestClient

from src.api.index import app
from src.configs.settings import get_settings
from tests.infraestructura.endpoints.conftest import extract_payload, get_first_record

client = TestClient(app)


"""
Tests para el endpoint /stock - listado de stock
"""
import pytest
from fastapi.testclient import TestClient

from src.api.index import app
from src.configs.settings import get_settings

client = TestClient(app)


class TestGetStock:
    """Tests para GET /stock - listado y filtrado de stock"""

    def test_get_stock_sin_filtros(self, auth_token):
        """Verifica que se obtiene la lista de stock con paginación."""
        response = client.get(
            "/stock",
            params={"limit": 5, "offset": 0},
            headers={"Authorization": f"Bearer {auth_token}"}
        )
        assert response.status_code == 200
        payload = extract_payload(response)
        assert payload is not None

    def test_get_stock_con_limit(self, auth_token):
        """Verifica el límite de registros en la paginación."""
        response = client.get(
            "/stock",
            params={"limit": 3, "offset": 0},
            headers={"Authorization": f"Bearer {auth_token}"}
        )
        assert response.status_code == 200
        payload = extract_payload(response)
        if isinstance(payload, list):
            assert len(payload) <= 3

    def test_get_stock_con_filtro_q(self, auth_token):
        """Verifica filtrado por q en stock."""
        response = client.get(
            "/stock",
            params={"q": "Carne", "limit": 10},
            headers={"Authorization": f"Bearer {auth_token}"}
        )
        assert response.status_code == 200
        payload = extract_payload(response)
        if isinstance(payload, list):
            for item in payload:
                producto = str(item.get("producto") or "")
                assert "carne" in producto.lower()



class TestGetStock:
    """Tests para GET /stock - listado y filtrado de stock"""

    def test_get_stock_sin_filtros(self, auth_token):
        """Verifica que se obtiene la lista de registros de stock con paginación."""
        response = client.get(
            "/stock",
            params={"limit": 5, "offset": 0},
            headers={"Authorization": f"Bearer {auth_token}"}
        )
        assert response.status_code == 200
        payload = extract_payload(response)
        assert payload is not None

    def test_get_stock_con_limit(self, auth_token):
        """Verifica el límite de registros en la paginación."""
        response = client.get(
            "/stock",
            params={"limit": 3, "offset": 0},
            headers={"Authorization": f"Bearer {auth_token}"}
        )
        assert response.status_code == 200
        payload = extract_payload(response)
        if isinstance(payload, list):
            assert len(payload) <= 3

    def test_get_stock_con_offset(self, auth_token):
        """Verifica el desplazamiento en la paginación."""
        response = client.get(
            "/stock",
            params={"limit": 5, "offset": 10},
            headers={"Authorization": f"Bearer {auth_token}"}
        )
        assert response.status_code == 200
        payload = extract_payload(response)
        if isinstance(payload, list):
            assert len(payload) <= 5

    def test_get_stock_con_producto(self, auth_token):
        """Verifica filtrado por el código de detalle de producto."""
        stock_base = get_first_record(client, "/stock/", auth_token)
        codigo_detalle = (
            stock_base.get("id_detalleproductofk")
            if stock_base
            else "__detalle_inexistente__"
        )
        response = client.get(
            "/stock/",
            params={"id_detalleproductofk": codigo_detalle, "limit": 10},
            headers={"Authorization": f"Bearer {auth_token}"}
        )
        assert response.status_code == 200
        payload = extract_payload(response)
        assert isinstance(payload, list)
        if stock_base:
            assert payload
            for item in payload:
                assert item.get("id_detalleproductofk") == codigo_detalle
        else:
            assert payload == []

    def test_get_stock_con_ingrediente(self, auth_token):
        """Verifica filtrado por ID de stock."""
        stock_base = get_first_record(client, "/stock/", auth_token)
        stock_id = stock_base.get("id") if stock_base else -1
        response = client.get(
            "/stock/",
            params={"id": stock_id, "limit": 10},
            headers={"Authorization": f"Bearer {auth_token}"}
        )
        assert response.status_code == 200
        payload = extract_payload(response)
        assert isinstance(payload, list)
        if stock_base:
            assert len(payload) == 1
            assert payload[0].get("id") == stock_id
        else:
            assert payload == []

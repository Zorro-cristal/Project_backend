"""
Tests para el endpoint /precio - listado de precios históricos
"""
import pytest
from fastapi.testclient import TestClient

from src.api.index import app
from src.configs.settings import get_settings
from tests.infraestructura.endpoints.conftest import extract_payload

client = TestClient(app)


"""
Tests para el endpoint /precio - listado de precios
"""
import pytest
from fastapi.testclient import TestClient

from src.api.index import app
from src.configs.settings import get_settings

client = TestClient(app)


class TestGetPrecios:
    """Tests para GET /precio - listado y filtrado de precios"""

    def test_get_precios_sin_filtros(self, auth_token):
        """Verifica que se obtiene la lista de precios con paginación."""
        response = client.get(
            "/precio",
            params={"limit": 6, "offset": 0},
            headers={"Authorization": f"Bearer {auth_token}"}
        )
        assert response.status_code == 200
        payload = extract_payload(response)
        assert payload is not None

    def test_get_precios_con_limit(self, auth_token):
        """Verifica el límite de registros en la paginación."""
        response = client.get(
            "/precio",
            params={"limit": 2, "offset": 0},
            headers={"Authorization": f"Bearer {auth_token}"}
        )
        assert response.status_code == 200
        payload = extract_payload(response)
        if isinstance(payload, list):
            assert len(payload) <= 2

    def test_get_precios_con_filtro_q(self, auth_token):
        """Verifica filtrado por q en precios."""
        response = client.get(
            "/precio",
            params={"q": "Hamburguesa", "limit": 10},
            headers={"Authorization": f"Bearer {auth_token}"}
        )
        assert response.status_code == 200
        payload = extract_payload(response)
        if isinstance(payload, list):
            for precio in payload:
                assert "Hamburguesa" in str(precio.get("nombre") or "").lower()


class TestGetPrecios:
    """Tests para GET /precio - listado y filtrado de precios"""

    def test_get_precios_sin_filtros(self, auth_token):
        """Verifica que se obtiene la lista de precios con paginación."""
        response = client.get(
            "/precio",
            params={"limit": 5, "offset": 0},
            headers={"Authorization": f"Bearer {auth_token}"}
        )
        assert response.status_code == 200
        payload = extract_payload(response)
        assert isinstance(payload, list) or payload is not None

    def test_get_precios_con_limit(self, auth_token):
        """Verifica el límite de registros en la paginación."""
        response = client.get(
            "/precio",
            params={"limit": 3, "offset": 0},
            headers={"Authorization": f"Bearer {auth_token}"}
        )
        assert response.status_code == 200
        payload = extract_payload(response)
        if isinstance(payload, list):
            assert len(payload) <= 3

    def test_get_precios_con_offset(self, auth_token):
        """Verifica el desplazamiento en la paginación."""
        response = client.get(
            "/precio",
            params={"limit": 5, "offset": 10},
            headers={"Authorization": f"Bearer {auth_token}"}
        )
        assert response.status_code == 200
        payload = extract_payload(response)
        if isinstance(payload, list):
            assert len(payload) <= 5

    def test_get_precios_con_barra(self, auth_token):
        """Verifica filtrado por código de barras."""
        response = client.get(
            "/precio",
            params={"cod_barra": "1234567890123", "limit": 10},
            headers={"Authorization": f"Bearer {auth_token}"}
        )
        assert response.status_code == 200
        payload = extract_payload(response)
        if isinstance(payload, list):
            for precio in payload:
                cod_barra = str(precio.get("cod_barra", "") or "")
                assert "1234567890123" in cod_barra.lower()

    def test_get_precios_con_producto(self, auth_token):
        """Verifica filtrado por nombre de producto."""
        response = client.get(
            "/precio",
            params={"producto": "Basic", "limit": 10},
            headers={"Authorization": f"Bearer {auth_token}"}
        )
        assert response.status_code == 200
        payload = extract_payload(response)
        if isinstance(payload, list):
            for precio in payload:
                producto = str(precio.get("producto", "") or "")
                assert "basic" in producto.lower()

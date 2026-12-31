"""
Tests para el endpoint /categoria - listado de categorías de productos
"""
import pytest
from fastapi.testclient import TestClient

from src.api.index import app
from src.configs.settings import get_settings
from tests.infraestructura.endpoints.conftest import extract_payload

client = TestClient(app)


"""
Tests para el endpoint /categoria - listado de categorías
"""
import pytest
from fastapi.testclient import TestClient

from src.api.index import app
from src.configs.settings import get_settings

client = TestClient(app)


class TestGetCategorias:
    """Tests para GET /categoria - listado y filtrado de categorías"""

    def test_get_categorias_sin_filtros(self, auth_token):
        """Verifica que se obtiene la lista de categorías con paginación."""
        response = client.get(
            "/categoria",
            params={"limit": 3, "offset": 0},
            headers={"Authorization": f"Bearer {auth_token}"}
        )
        assert response.status_code == 200
        payload = extract_payload(response)
        assert payload is not None

    def test_get_categorias_con_limit(self, auth_token):
        """Verifica el límite de registros en la paginación."""
        response = client.get(
            "/categoria",
            params={"limit": 2, "offset": 0},
            headers={"Authorization": f"Bearer {auth_token}"}
        )
        assert response.status_code == 200
        payload = extract_payload(response)
        if isinstance(payload, list):
            assert len(payload) <= 2

    def test_get_categorias_con_filtro_q(self, auth_token):
        """Verifica filtrado por q en categorías."""
        response = client.get(
            "/categoria",
            params={"q": "Hamburguesa", "limit": 10},
            headers={"Authorization": f"Bearer {auth_token}"}
        )
        assert response.status_code == 200
        payload = extract_payload(response)
        if isinstance(payload, list):
            for cat in payload:
                assert "Hamburguesa" in str(cat.get("nombre") or "").lower()


class TestGetCategorias:
    """Tests para GET /categoria - listado y filtrado de categorías"""

    def test_get_categorias_sin_filtros(self, auth_token):
        """Verifica que se obtiene la lista de categorías con paginación."""
        response = client.get(
            "/categoria",
            params={"limit": 5, "offset": 0},
            headers={"Authorization": f"Bearer {auth_token}"}
        )
        assert response.status_code == 200
        payload = extract_payload(response)
        assert isinstance(payload, list) or payload is not None

    def test_get_categorias_con_limit(self, auth_token):
        """Verifica el límite de registros en la paginación."""
        response = client.get(
            "/categoria",
            params={"limit": 3, "offset": 0},
            headers={"Authorization": f"Bearer {auth_token}"}
        )
        assert response.status_code == 200
        payload = extract_payload(response)
        if isinstance(payload, list):
            assert len(payload) <= 3

    def test_get_categorias_con_offset(self, auth_token):
        """Verifica el desplazamiento en la paginación."""
        response = client.get(
            "/categoria",
            params={"limit": 5, "offset": 10},
            headers={"Authorization": f"Bearer {auth_token}"}
        )
        assert response.status_code == 200
        payload = extract_payload(response)
        if isinstance(payload, list):
            assert len(payload) <= 5

    def test_get_categorias_con_nombre(self, auth_token):
        """Verifica filtrado por nombre de categoría."""
        response = client.get(
            "/categoria",
            params={"nombre": "Hamburguesas", "limit": 10},
            headers={"Authorization": f"Bearer {auth_token}"}
        )
        assert response.status_code == 200
        payload = extract_payload(response)
        if isinstance(payload, list):
            for cat in payload:
                assert str(cat.get("nombre", "")).lower() in "hamburguesas".lower()

    def test_get_categorias_con_descripcion(self, auth_token):
        """Verifica filtrado por descripción de categoría."""
        response = client.get(
            "/categoria",
            params={"descripcion": "clásicas", "limit": 10},
            headers={"Authorization": f"Bearer {auth_token}"}
        )
        assert response.status_code == 200
        payload = extract_payload(response)
        if isinstance(payload, list):
            for cat in payload:
                assert "clásicas" in str(cat.get("descripcion", "")).lower()

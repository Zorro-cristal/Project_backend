"""
Tests para el endpoint /ingrediente - listado de ingredientes
"""
import pytest
from fastapi.testclient import TestClient

from src.api.index import app
from src.configs.settings import get_settings
from tests.infraestructura.endpoints.conftest import extract_payload, get_first_record

client = TestClient(app)


"""
Tests para el endpoint /ingrediente - listado de ingredientes
"""
import pytest
from fastapi.testclient import TestClient

from src.api.index import app
from src.configs.settings import get_settings

client = TestClient(app)


class TestGetIngredientes:
    """Tests para GET /ingrediente - listado y filtrado de ingredientes"""

    def test_get_ingredientes_sin_filtros(self, auth_token):
        """Verifica que se obtiene la lista de ingredientes con paginación."""
        response = client.get(
            "/ingrediente",
            params={"limit": 8, "offset": 0},
            headers={"Authorization": f"Bearer {auth_token}"}
        )
        assert response.status_code == 200
        payload = extract_payload(response)
        assert payload is not None

    def test_get_ingredientes_con_limit(self, auth_token):
        """Verifica el límite de registros en la paginación."""
        response = client.get(
            "/ingrediente",
            params={"limit": 4, "offset": 0},
            headers={"Authorization": f"Bearer {auth_token}"}
        )
        assert response.status_code == 200
        payload = extract_payload(response)
        if isinstance(payload, list):
            assert len(payload) <= 4

    def test_get_ingredientes_con_filtro_q(self, auth_token):
        """Verifica filtrado por q en ingredientes."""
        response = client.get(
            "/ingrediente",
            params={"q": "Carne", "limit": 10},
            headers={"Authorization": f"Bearer {auth_token}"}
        )
        assert response.status_code == 200
        payload = extract_payload(response)
        if isinstance(payload, list):
            for ing in payload:
                assert "Carne" in str(ing.get("nombre") or "").lower()


class TestGetIngredientes:
    """Tests para GET /ingrediente - listado y filtrado de ingredientes"""

    def test_get_ingredientes_sin_filtros(self, auth_token):
        """Verifica que se obtiene la lista de ingredientes con paginación."""
        response = client.get(
            "/ingrediente",
            params={"limit": 5, "offset": 0},
            headers={"Authorization": f"Bearer {auth_token}"}
        )
        assert response.status_code == 200
        payload = extract_payload(response)
        assert isinstance(payload, list) or payload is not None

    def test_get_ingredientes_con_limit(self, auth_token):
        """Verifica el límite de registros en la paginación."""
        response = client.get(
            "/ingrediente",
            params={"limit": 3, "offset": 0},
            headers={"Authorization": f"Bearer {auth_token}"}
        )
        assert response.status_code == 200
        payload = extract_payload(response)
        if isinstance(payload, list):
            assert len(payload) <= 3

    def test_get_ingredientes_con_offset(self, auth_token):
        """Verifica el desplazamiento en la paginación."""
        response = client.get(
            "/ingrediente",
            params={"limit": 5, "offset": 10},
            headers={"Authorization": f"Bearer {auth_token}"}
        )
        assert response.status_code == 200
        payload = extract_payload(response)
        if isinstance(payload, list):
            assert len(payload) <= 5

    def test_get_ingredientes_con_id(self, auth_token):
        """Verifica filtrado por el ID de ingrediente."""
        ingrediente_base = get_first_record(client, "/ingrediente/", auth_token)
        ingrediente_id = ingrediente_base.get("id") if ingrediente_base else -1
        response = client.get(
            "/ingrediente/",
            params={"id": ingrediente_id, "limit": 10},
            headers={"Authorization": f"Bearer {auth_token}"}
        )
        assert response.status_code == 200
        payload = extract_payload(response)
        assert isinstance(payload, list)
        if ingrediente_base:
            assert payload
            assert all(item.get("id") == ingrediente_id for item in payload)
        else:
            assert payload == []

    def test_get_ingredientes_con_producto_ingrediente(self, auth_token):
        """Verifica filtrado por la FK del producto ingrediente."""
        ingrediente_base = get_first_record(client, "/ingrediente/", auth_token)
        producto_id = (ingrediente_base or {}).get("id_producto_ingredientefk")
        tiene_producto_ingrediente = producto_id is not None
        if not tiene_producto_ingrediente:
            producto_id = -1
        response = client.get(
            "/ingrediente/",
            params={"id_producto_ingredientefk": producto_id, "limit": 10},
            headers={"Authorization": f"Bearer {auth_token}"}
        )
        assert response.status_code == 200
        payload = extract_payload(response)
        assert isinstance(payload, list)
        if tiene_producto_ingrediente:
            assert payload
            assert all(
                item.get("id_producto_ingredientefk") == producto_id
                for item in payload
            )
        else:
            assert payload == []

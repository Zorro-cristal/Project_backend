"""
Tests para el endpoint /caja - listado de cajas (pos)
"""
import pytest
from fastapi.testclient import TestClient

from src.api.index import app
from src.configs.settings import get_settings
from tests.infraestructura.endpoints.conftest import extract_payload, get_first_record

client = TestClient(app)


"""
Tests para el endpoint /caja - listado de cajas (pos)
"""
import pytest
from fastapi.testclient import TestClient

from src.api.index import app
from src.configs.settings import get_settings

client = TestClient(app)


class TestGetCajas:
    """Tests para GET /caja - listado y filtrado de cajas"""

    def test_get_caja_sin_filtros(self, auth_token):
        """Verifica que se obtiene la lista de cajas con paginación."""
        response = client.get(
            "/caja",
            params={"limit": 5, "offset": 0},
            headers={"Authorization": f"Bearer {auth_token}"}
        )
        assert response.status_code == 200
        payload = extract_payload(response)
        assert payload is not None

    def test_get_caja_con_limit(self, auth_token):
        """Verifica el límite de registros en la paginación."""
        response = client.get(
            "/caja",
            params={"limit": 3, "offset": 0},
            headers={"Authorization": f"Bearer {auth_token}"}
        )
        assert response.status_code == 200
        payload = extract_payload(response)
        if isinstance(payload, list):
            assert len(payload) <= 3

    def test_get_caja_con_offset(self, auth_token):
        """Verifica el desplazamiento en la paginación."""
        response = client.get(
            "/caja",
            params={"limit": 5, "offset": 10},
            headers={"Authorization": f"Bearer {auth_token}"}
        )
        assert response.status_code == 200
        payload = extract_payload(response)
        if isinstance(payload, list):
            assert len(payload) <= 5

    def test_get_caja_con_id(self, auth_token):
        """Verifica filtrado por ID de la caja."""
        caja_base = get_first_record(client, "/caja/", auth_token)
        caja_id = caja_base.get("id") if caja_base else -1
        response = client.get(
            "/caja/",
            params={"id": caja_id, "limit": 10},
            headers={"Authorization": f"Bearer {auth_token}"}
        )
        assert response.status_code == 200
        payload = extract_payload(response)
        assert isinstance(payload, list)
        if caja_base:
            assert len(payload) == 1
            assert payload[0].get("id") == caja_id
        else:
            assert payload == []


class TestGetCajas:
    """Tests para GET /caja - listado y filtrado de cajas"""

    def test_get_caja_sin_filtros(self, auth_token):
        """Verifica que se obtiene la lista de cajas con paginación."""
        response = client.get(
            "/caja",
            params={"limit": 5, "offset": 0},
            headers={"Authorization": f"Bearer {auth_token}"}
        )
        assert response.status_code == 200
        payload = extract_payload(response)
        assert payload is not None

    def test_get_caja_con_limit(self, auth_token):
        """Verifica el límite de registros en la paginación."""
        response = client.get(
            "/caja",
            params={"limit": 3, "offset": 0},
            headers={"Authorization": f"Bearer {auth_token}"}
        )
        assert response.status_code == 200
        payload = extract_payload(response)
        if isinstance(payload, list):
            assert len(payload) <= 3

    def test_get_caja_con_offset(self, auth_token):
        """Verifica el desplazamiento en la paginación."""
        response = client.get(
            "/caja",
            params={"limit": 5, "offset": 10},
            headers={"Authorization": f"Bearer {auth_token}"}
        )
        assert response.status_code == 200
        payload = extract_payload(response)
        if isinstance(payload, list):
            assert len(payload) <= 5

    def test_get_caja_con_id(self, auth_token):
        """Verifica filtrado por ID de la caja."""
        caja_base = get_first_record(client, "/caja/", auth_token)
        caja_id = caja_base.get("id") if caja_base else -1
        response = client.get(
            "/caja/",
            params={"id": caja_id, "limit": 10},
            headers={"Authorization": f"Bearer {auth_token}"}
        )
        assert response.status_code == 200
        payload = extract_payload(response)
        assert isinstance(payload, list)
        if caja_base:
            assert len(payload) == 1
            assert payload[0].get("id") == caja_id
        else:
            assert payload == []

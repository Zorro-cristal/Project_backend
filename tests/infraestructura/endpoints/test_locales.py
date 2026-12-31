"""
Tests para el endpoint /local - listado de locales
"""
import pytest
from fastapi.testclient import TestClient

from src.api.index import app
from src.configs.settings import get_settings
from tests.infraestructura.endpoints.conftest import extract_payload

client = TestClient(app)


"""
Tests para el endpoint /local - listado de locales
"""
import pytest
from fastapi.testclient import TestClient

from src.api.index import app
from src.configs.settings import get_settings

client = TestClient(app)


class TestGetLocales:
    """Tests para GET /local - listado y filtrado de locales"""

    def test_get_local_sin_filtros(self, auth_token):
        """Verifica que se obtiene la lista de locales con paginación."""
        response = client.get(
            "/local",
            params={"limit": 5, "offset": 0},
            headers={"Authorization": f"Bearer {auth_token}"}
        )
        assert response.status_code == 200
        payload = extract_payload(response)
        assert payload is not None

    def test_get_local_con_limit(self, auth_token):
        """Verifica el límite de registros en la paginación."""
        response = client.get(
            "/local",
            params={"limit": 3, "offset": 0},
            headers={"Authorization": f"Bearer {auth_token}"}
        )
        assert response.status_code == 200
        payload = extract_payload(response)
        if isinstance(payload, list):
            assert len(payload) <= 3

    def test_get_local_con_filtro_q(self, auth_token):
        """Verifica filtrado por q en locales."""
        response = client.get(
            "/local",
            params={"q": "central", "limit": 10},
            headers={"Authorization": f"Bearer {auth_token}"}
        )
        assert response.status_code == 200
        payload = extract_payload(response)
        if isinstance(payload, list):
            for local in payload:
                nombre_local = str(local.get("nombre") or "")
                assert "central" in nombre_local.lower()



class TestGetLocales:
    """Tests para GET /local - listado y filtrado de locales"""

    def test_get_local_sin_filtros(self, auth_token):
        """Verifica que se obtiene la lista de locales con paginación."""
        response = client.get(
            "/local",
            params={"limit": 5, "offset": 0},
            headers={"Authorization": f"Bearer {auth_token}"}
        )
        assert response.status_code == 200
        payload = extract_payload(response)
        assert payload is not None

    def test_get_local_con_limit(self, auth_token):
        """Verifica el límite de registros en la paginación."""
        response = client.get(
            "/local",
            params={"limit": 3, "offset": 0},
            headers={"Authorization": f"Bearer {auth_token}"}
        )
        assert response.status_code == 200
        payload = extract_payload(response)
        if isinstance(payload, list):
            assert len(payload) <= 3

    def test_get_local_con_offset(self, auth_token):
        """Verifica el desplazamiento en la paginación."""
        response = client.get(
            "/local",
            params={"limit": 5, "offset": 10},
            headers={"Authorization": f"Bearer {auth_token}"}
        )
        assert response.status_code == 200
        payload = extract_payload(response)
        if isinstance(payload, list):
            assert len(payload) <= 5

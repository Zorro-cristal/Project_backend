"""
Tests para el endpoint /cliente - listado de clientes
"""
import pytest
from fastapi.testclient import TestClient

from src.api.index import app
from src.configs.settings import get_settings
from tests.infraestructura.endpoints.conftest import extract_payload

client = TestClient(app)


"""
Tests para el endpoint /cliente - listado de clientes
"""
import pytest
from fastapi.testclient import TestClient

from src.api.index import app
from src.configs.settings import get_settings

client = TestClient(app)


class TestGetClientes:
    """Tests para GET /cliente - listado y filtrado de clientes"""

    def test_get_clientes_sin_filtros(self, auth_token):
        """Verifica que se obtiene la lista de clientes con paginación."""
        response = client.get(
            "/cliente",
            params={"limit": 5, "offset": 0},
            headers={"Authorization": f"Bearer {auth_token}"}
        )
        assert response.status_code == 200
        payload = extract_payload(response)
        assert payload is not None

    def test_get_clientes_con_limit(self, auth_token):
        """Verifica el límite de registros en la paginación."""
        response = client.get(
            "/cliente",
            params={"limit": 3, "offset": 0},
            headers={"Authorization": f"Bearer {auth_token}"}
        )
        assert response.status_code == 200
        payload = extract_payload(response)
        if isinstance(payload, list):
            assert len(payload) <= 3

    def test_get_clientes_con_filtro_q(self, auth_token):
        """Verifica filtrado por q en clientes."""
        response = client.get(
            "/cliente",
            params={"q": "a", "limit": 10},
            headers={"Authorization": f"Bearer {auth_token}"}
        )
        assert response.status_code == 200
        payload = extract_payload(response)
        if isinstance(payload, list):
            for cliente in payload:
                assert "personas" in cliente



class TestGetClientes:
    """Tests para GET /cliente - listado y filtrado de clientes"""

    def test_get_clientes_sin_filtros(self, auth_token):
        """Verifica que se obtiene la lista de clientes con paginación."""
        response = client.get(
            "/cliente",
            params={"limit": 5, "offset": 0},
            headers={"Authorization": f"Bearer {auth_token}"}
        )
        assert response.status_code == 200
        payload = extract_payload(response)
        assert isinstance(payload, list) or payload is not None

    def test_get_clientes_con_limit(self, auth_token):
        """Verifica el límite de registros en la paginación."""
        response = client.get(
            "/cliente",
            params={"limit": 3, "offset": 0},
            headers={"Authorization": f"Bearer {auth_token}"}
        )
        assert response.status_code == 200
        payload = extract_payload(response)
        if isinstance(payload, list):
            assert len(payload) <= 3

    def test_get_clientes_con_offset(self, auth_token):
        """Verifica el desplazamiento en la paginación."""
        response = client.get(
            "/cliente",
            params={"limit": 5, "offset": 10},
            headers={"Authorization": f"Bearer {auth_token}"}
        )
        assert response.status_code == 200
        payload = extract_payload(response)
        if isinstance(payload, list):
            assert len(payload) <= 5

    def test_get_clientes_con_busqueda(self, auth_token):
        """Verifica filtrado por búsqueda en nombres/apellidos."""
        response = client.get(
            "/cliente",
            params={"q": "a", "limit": 10},
            headers={"Authorization": f"Bearer {auth_token}"}
        )
        assert response.status_code == 200
        payload = extract_payload(response)
        if isinstance(payload, list):
            for cliente in payload:
                persona = cliente.get("persona") or cliente.get("personas") or {}
                nombres = str(persona.get("nombres") or "")
                apellidos = str(persona.get("apellidos") or "")
                assert "a" in (nombres + apellidos).lower()

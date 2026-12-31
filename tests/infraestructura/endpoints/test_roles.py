"""
Tests para el endpoint /rol - listado de roles del sistema
"""
import pytest
from fastapi.testclient import TestClient

from src.api.index import app
from src.configs.settings import get_settings
from tests.infraestructura.endpoints.conftest import extract_payload

client = TestClient(app)


"""
Tests para el endpoint /rol - listado de roles
"""
import pytest
from fastapi.testclient import TestClient

from src.api.index import app
from src.configs.settings import get_settings

client = TestClient(app)


class TestGetRoles:
    """Tests para GET /rol - listado y filtrado de roles"""

    def test_get_roles_sin_filtros(self, auth_token):
        """Verifica que se obtiene la lista de roles con paginación."""
        response = client.get(
            "/rol",
            params={"limit": 5, "offset": 0},
            headers={"Authorization": f"Bearer {auth_token}"}
        )
        assert response.status_code == 200
        payload = extract_payload(response)
        assert payload is not None

    def test_get_roles_con_limit(self, auth_token):
        """Verifica el límite de registros en la paginación."""
        response = client.get(
            "/rol",
            params={"limit": 2, "offset": 0},
            headers={"Authorization": f"Bearer {auth_token}"}
        )
        assert response.status_code == 200
        payload = extract_payload(response)
        if isinstance(payload, list):
            assert len(payload) <= 2

    def test_get_roles_con_filtro_q(self, auth_token):
        """Verifica filtrado por q en roles."""
        response = client.get(
            "/rol",
            params={"q": "Admin", "limit": 10},
            headers={"Authorization": f"Bearer {auth_token}"}
        )
        assert response.status_code == 200
        payload = extract_payload(response)
        if isinstance(payload, list):
            for rol in payload:
                assert "admin" in str(rol.get("nombre") or "").lower()


class TestGetRols:
    """Tests para GET /rol - listado y filtrado de roles"""

    def test_get_rol_sin_filtros(self, auth_token):
        """Verifica que se obtiene la lista de roles con paginación."""
        response = client.get(
            "/rol",
            params={"limit": 5, "offset": 0},
            headers={"Authorization": f"Bearer {auth_token}"}
        )
        assert response.status_code == 200
        payload = extract_payload(response)
        assert isinstance(payload, list) or payload is not None

    def test_get_rol_con_limit(self, auth_token):
        """Verifica el límite de registros en la paginación."""
        response = client.get(
            "/rol",
            params={"limit": 3, "offset": 0},
            headers={"Authorization": f"Bearer {auth_token}"}
        )
        assert response.status_code == 200
        payload = extract_payload(response)
        if isinstance(payload, list):
            assert len(payload) <= 3

    def test_get_rol_con_offset(self, auth_token):
        """Verifica el desplazamiento en la paginación."""
        response = client.get(
            "/rol",
            params={"limit": 5, "offset": 10},
            headers={"Authorization": f"Bearer {auth_token}"}
        )
        assert response.status_code == 200
        payload = extract_payload(response)
        if isinstance(payload, list):
            assert len(payload) <= 5

    def test_get_rol_con_nombre(self, auth_token):
        """Verifica filtrado por nombre del rol."""
        response = client.get(
            "/rol",
            params={"nombre": "Admin", "limit": 10},
            headers={"Authorization": f"Bearer {auth_token}"}
        )
        assert response.status_code == 200
        payload = extract_payload(response)
        if isinstance(payload, list):
            for rol in payload:
                nombre = str(rol.get("nombre") or "")
                assert "admin" in nombre.lower()

    def test_get_rol_con_observacion(self, auth_token):
        """Verifica filtrado por observación del rol."""
        response = client.get(
            "/rol",
            params={"observacion": "Acceso", "limit": 10},
            headers={"Authorization": f"Bearer {auth_token}"}
        )
        assert response.status_code == 200
        payload = extract_payload(response)
        if isinstance(payload, list):
            for rol in payload:
                observacion = str(rol.get("observacion", "") or "")
                assert "acceso" in observacion.lower()

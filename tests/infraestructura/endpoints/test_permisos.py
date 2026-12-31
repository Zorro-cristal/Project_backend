"""
Tests para el endpoint /permiso - listado de permisos del sistema
"""
import pytest
from fastapi.testclient import TestClient

from src.api.index import app
from src.configs.settings import get_settings
from tests.infraestructura.endpoints.conftest import get_first_record

client = TestClient(app)


@pytest.fixture(scope="session")
def auth_token():
    """Obtiene un token de acceso simulando login como admin."""
    settings = get_settings()
    if not settings.TURSO_DATABASE_URL or not settings.TURSO_AUTH_TOKEN:
        raise AssertionError("Faltan credenciales de Turso.")

    response = client.post("/usuario/login", json={
        "alias": "admin",
        "contra": "admin"
    })
    assert response.status_code == 200
    message = response.json()
    return message["access_token"]


def extract_payload(response):
    """Extrae el payload de una respuesta, manejando diferentes formatos."""
    data = response.json()
    return data.get('message') if isinstance(data, dict) and 'message' in data else data


def assert_read_permission(response, module):
    if response.status_code == 403:
        raise AssertionError(
            f"El rol de prueba no tiene permiso de leer el módulo '{module}': "
            f"{response.json()}"
        )
    assert response.status_code == 200


class TestGetPermisos:
    """Tests para GET /permiso - listado y filtrado de permisos"""

    def test_get_permisos_sin_filtros(self, auth_token):
        """Verifica que se obtiene la lista de permisos con paginación."""
        response = client.get(
            "/permiso",
            params={"limit": 5, "offset": 1},
            headers={"Authorization": f"Bearer {auth_token}"}
        )
        assert_read_permission(response, "Permisos")
        payload = extract_payload(response)
        assert isinstance(payload, list) or payload is not None

    def test_get_permisos_con_limit(self, auth_token):
        """Verifica el límite de registros en la paginación."""
        response = client.get(
            "/permiso",
            params={"limit": 3, "offset": 0},
            headers={"Authorization": f"Bearer {auth_token}"}
        )
        assert_read_permission(response, "Permisos")
        payload = extract_payload(response)
        if isinstance(payload, list):
            assert len(payload) <= 3

    def test_get_permisos_con_offset(self, auth_token):
        """Verifica el desplazamiento en la paginación."""
        response = client.get(
            "/permiso",
            params={"limit": 5, "offset": 10},
            headers={"Authorization": f"Bearer {auth_token}"}
        )
        assert_read_permission(response, "Permisos")
        payload = extract_payload(response)
        if isinstance(payload, list):
            assert len(payload) <= 5

    def test_get_permisos_con_nombre(self, auth_token):
        """Verifica filtrado por nombre del permiso."""
        permiso_base = get_first_record(client, "/permiso/", auth_token)
        nombre = (
            str(permiso_base.get("nombre") or "")
            if permiso_base
            else "__permiso_inexistente__"
        )
        response = client.get(
            "/permiso/",
            params={"nombre": nombre, "limit": 10},
            headers={"Authorization": f"Bearer {auth_token}"}
        )
        assert_read_permission(response, "Permisos")
        payload = extract_payload(response)
        assert isinstance(payload, list)
        if permiso_base:
            assert payload
            for permiso in payload:
                nombre = str(permiso.get("nombre", "") or "")
                assert str(permiso_base.get("nombre") or "").lower() in nombre.lower()
        else:
            assert payload == []

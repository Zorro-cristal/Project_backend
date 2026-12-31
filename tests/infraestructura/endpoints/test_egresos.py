import pytest
from fastapi.testclient import TestClient

from src.api.index import app
from src.configs.settings import get_settings

# Inicializa el cliente de prueba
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


class TestGetEgresos:
    """Tests para GET /egreso - listado de egresos"""

    def test_get_egreso_sin_filtros(self, auth_token):
        """Verifica que se obtiene la lista de egresos con paginación."""
        response = client.get(
            "/egreso",
            params={"limit": 5, "offset": 0},
            headers={"Authorization": f"Bearer {auth_token}"}
        )
        assert response.status_code == 200
        payload = extract_payload(response)
        assert payload is not None

    def test_get_egreso_con_limit(self, auth_token):
        """Verifica el límite de registros en la paginación."""
        response = client.get(
            "/egreso",
            params={"limit": 3, "offset": 0},
            headers={"Authorization": f"Bearer {auth_token}"}
        )
        assert response.status_code == 200
        payload = extract_payload(response)
        if isinstance(payload, list):
            assert len(payload) <= 3

    def test_get_egreso_con_offset(self, auth_token):
        """Verifica el desplazamiento en la paginación."""
        response = client.get(
            "/egreso",
            params={"limit": 5, "offset": 10},
            headers={"Authorization": f"Bearer {auth_token}"}
        )
        assert response.status_code == 200
        payload = extract_payload(response)
        assert payload is not None

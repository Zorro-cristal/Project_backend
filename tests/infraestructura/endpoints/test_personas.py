import pytest
from fastapi.testclient import TestClient

from src.api.index import app
from src.configs.settings import get_settings
from tests.infraestructura.endpoints.conftest import extract_payload, get_first_record


client = TestClient(app)


@pytest.fixture(scope="session")
def auth_token():
    settings = get_settings()
    if not settings.TURSO_DATABASE_URL or not settings.TURSO_AUTH_TOKEN:
        raise AssertionError("Faltan credenciales de Turso.")

    response = client.post(
        "/usuario/login",
        json={"alias": "admin", "contra": "admin"},
    )
    assert response.status_code == 200
    return response.json()["access_token"]


def assert_read_permission(response):
    assert response.status_code == 200, response.json()


class TestGetPersonas:
    def test_get_personas_sin_filtros(self, auth_token):
        response = client.get(
            "/persona",
            params={"limit": 5, "offset": 0},
            headers={"Authorization": f"Bearer {auth_token}"},
        )
        assert_read_permission(response)
        assert extract_payload(response) is not None

    def test_get_personas_con_limit(self, auth_token):
        response = client.get(
            "/persona",
            params={"limit": 3, "offset": 0},
            headers={"Authorization": f"Bearer {auth_token}"},
        )
        assert_read_permission(response)
        payload = extract_payload(response)
        if isinstance(payload, list):
            assert len(payload) <= 3

    def test_get_personas_con_offset(self, auth_token):
        response = client.get(
            "/persona",
            params={"limit": 5, "offset": 10},
            headers={"Authorization": f"Bearer {auth_token}"},
        )
        assert_read_permission(response)
        payload = extract_payload(response)
        if isinstance(payload, list):
            assert len(payload) <= 5

    def test_get_personas_con_cedula(self, auth_token):
        persona_base = get_first_record(client, "/persona/", auth_token)
        cedula = persona_base.get("cedula") if persona_base else -1
        response = client.get(
            "/persona",
            params={"cedula": cedula, "limit": 10},
            headers={"Authorization": f"Bearer {auth_token}"},
        )
        assert_read_permission(response)
        payload = extract_payload(response)
        assert isinstance(payload, list)
        if persona_base:
            assert payload
            assert all(persona.get("cedula") == cedula for persona in payload)
        else:
            assert payload == []

    def test_get_personas_con_nombres(self, auth_token):
        persona_base = get_first_record(client, "/persona/", auth_token)
        nombres = (
            str(persona_base.get("nombres") or "")
            if persona_base
            else "__persona_inexistente__"
        )
        response = client.get(
            "/persona",
            params={"nombres": nombres, "limit": 10},
            headers={"Authorization": f"Bearer {auth_token}"},
        )
        assert_read_permission(response)
        payload = extract_payload(response)
        assert isinstance(payload, list)
        if persona_base:
            assert payload
            assert all(
                nombres.lower() in str(persona.get("nombres") or "").lower()
                for persona in payload
            )
        else:
            assert payload == []

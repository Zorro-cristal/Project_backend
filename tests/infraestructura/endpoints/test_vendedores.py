"""
Tests para el endpoint /vendedor - listado de vendedores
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


class TestGetVendedores:
    """Tests para GET /vendedor - listado y filtrado de vendedores"""

    def test_get_vendedor_sin_filtros(self, auth_token):
        """Verifica que se obtiene la lista de vendedores con paginación."""
        response = client.get(
            "/vendedor",
            params={"limit": 5, "offset": 0},
            headers={"Authorization": f"Bearer {auth_token}"}
        )
        assert response.status_code == 200
        payload = extract_payload(response)
        assert payload is not None

    def test_get_vendedor_con_limit(self, auth_token):
        """Verifica el límite de registros en la paginación."""
        response = client.get(
            "/vendedor",
            params={"limit": 3, "offset": 0},
            headers={"Authorization": f"Bearer {auth_token}"}
        )
        assert response.status_code == 200
        payload = extract_payload(response)
        if isinstance(payload, list):
            assert len(payload) <= 3

    def test_get_vendedor_con_offset(self, auth_token):
        """Verifica el desplazamiento en la paginación."""
        response = client.get(
            "/vendedor",
            params={"limit": 5, "offset": 10},
            headers={"Authorization": f"Bearer {auth_token}"}
        )
        assert response.status_code == 200
        payload = extract_payload(response)
        if isinstance(payload, list):
            assert len(payload) <= 5

    def test_get_vendedor_con_filtro_q_numerico(self, auth_token):
        """Verifica que filtros numéricos buscan en id y cedula."""
        vendedor_base = get_first_record(client, "/vendedor/", auth_token)
        vendedor_id = str((vendedor_base or {}).get("id") or "")
        q = vendedor_id or "999999999"
        response = client.get(
            "/vendedor/",
            params={"q": q, "limit": 10},
            headers={"Authorization": f"Bearer {auth_token}"}
        )
        assert response.status_code == 200
        payload = extract_payload(response)
        assert isinstance(payload, list)
        if vendedor_base:
            assert any(str(vendedor.get("id") or "") == vendedor_id for vendedor in payload)
        else:
            assert payload == []

    def test_get_vendedor_con_filtro_q_textual(self, auth_token):
        """Verifica que filtros textuales buscan en nombres y apellidos."""
        vendedor_base = get_first_record(client, "/vendedor/", auth_token)
        usuario_id = (vendedor_base or {}).get("id_usuariofk")
        persona = {}
        if usuario_id is not None:
            usuario_response = client.get(
                "/usuario/",
                params={"id": usuario_id, "limit": 1},
                headers={"Authorization": f"Bearer {auth_token}"},
            )
            assert usuario_response.status_code == 200, usuario_response.json()
            usuarios = extract_payload(usuario_response)
            assert isinstance(usuarios, list)
            if usuarios:
                persona = usuarios[0].get("personas") or {}
        q = (
            str(persona.get("nombres") or persona.get("apellidos") or "")
            or "__persona_inexistente__"
        )
        response = client.get(
            "/vendedor/",
            params={"q": q, "limit": 10},
            headers={"Authorization": f"Bearer {auth_token}"}
        )
        assert response.status_code == 200
        payload = extract_payload(response)
        assert isinstance(payload, list)
        if vendedor_base and q != "__persona_inexistente__":
            assert any(
                vendedor.get("id") == vendedor_base.get("id")
                for vendedor in payload
            )
        else:
            assert payload == []

    def test_get_vendedor_con_incluye_usuario(self, auth_token):
        """Verifica inclusión de información del usuario en vendedor."""
        response = client.get(
            "/vendedor",
            params={"limit": 5},
            headers={"Authorization": f"Bearer {auth_token}"}
        )
        assert response.status_code == 200
        payload = extract_payload(response)
        if isinstance(payload, list):
            for vendedor in payload:
                # Verifica que la información del usuario esté incluida
                usuario_info = str(vendedor).lower()
                assert "alias_usuario" in usuario_info or "estado_usuario" in usuario_info

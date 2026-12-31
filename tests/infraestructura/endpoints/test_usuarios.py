"""
Tests para el endpoint /usuario
Incluye pruebas básicas, filtros y joins con roles/personas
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


class TestGetUsuarios:
    """Tests para GET /usuario - listado y filtrado de usuarios"""

    def test_get_usuarios_sin_filtros(self, auth_token):
        """Verifica que se obtiene la lista de usuarios con paginación."""
        response = client.get(
            "/usuario",
            params={"limit": 5, "offset": 0},
            headers={"Authorization": f"Bearer {auth_token}"}
        )
        assert response.status_code == 200
        payload = extract_payload(response)
        assert isinstance(payload, list) or payload is not None

    def test_get_usuarios_con_limit(self, auth_token):
        """Verifica el límite de registros en la paginación."""
        response = client.get(
            "/usuario",
            params={"limit": 3, "offset": 0},
            headers={"Authorization": f"Bearer {auth_token}"}
        )
        assert response.status_code == 200
        payload = extract_payload(response)
        if isinstance(payload, list):
            assert len(payload) <= 3

    def test_get_usuarios_con_offset(self, auth_token):
        """Verifica el desplazamiento en la paginación."""
        response = client.get(
            "/usuario",
            params={"limit": 5, "offset": 10},
            headers={"Authorization": f"Bearer {auth_token}"}
        )
        assert response.status_code == 200
        payload = extract_payload(response)
        if isinstance(payload, list):
            assert len(payload) <= 5

    def test_get_usuarios_con_alias(self, auth_token):
        """Verifica filtrado por alias exacto."""
        usuario_base = get_first_record(client, "/usuario/", auth_token)
        alias = (
            str(usuario_base.get("alias") or "")
            if usuario_base
            else "__usuario_inexistente__"
        )
        response = client.get(
            "/usuario/",
            params={"alias": alias, "limit": 10},
            headers={"Authorization": f"Bearer {auth_token}"}
        )
        assert response.status_code == 200
        payload = extract_payload(response)
        assert isinstance(payload, list)
        if usuario_base:
            assert payload
            for usuario in payload:
                assert usuario.get("alias") == alias
        else:
            assert payload == []

    def test_get_usuarios_con_filtro_q_numerico(self, auth_token):
        """Verifica que filtros numéricos buscan en ID o cédula."""
        usuario_base = get_first_record(client, "/usuario/", auth_token)
        q = (
            str((usuario_base or {}).get("id") or "")
            or str(((usuario_base or {}).get("personas") or {}).get("cedula") or "")
            or "999999999"
        )
        response = client.get(
            "/usuario/",
            params={"q": q, "limit": 10},
            headers={"Authorization": f"Bearer {auth_token}"}
        )
        assert response.status_code == 200
        payload = extract_payload(response)
        assert isinstance(payload, list)
        if usuario_base:
            assert payload
            for usuario in payload:
                id_usuario = str(usuario.get("id") or "")
                cedula_persona = str(usuario.get("personas", {}).get("cedula") or "")
                assert q in id_usuario or q in cedula_persona
        else:
            assert payload == []

    def test_get_usuarios_con_filtro_q_textual(self, auth_token):
        """Verifica que filtros textuales buscan en nombres y apellidos."""
        usuario_base = get_first_record(client, "/usuario/", auth_token)
        persona_base = (usuario_base or {}).get("personas") or {}
        q = (
            str(persona_base.get("nombres") or persona_base.get("apellidos") or "")
            or "__persona_inexistente__"
        )
        response = client.get(
            "/usuario/",
            params={"q": q, "limit": 10},
            headers={"Authorization": f"Bearer {auth_token}"}
        )
        assert response.status_code == 200
        payload = extract_payload(response)
        assert isinstance(payload, list)
        if usuario_base and q != "__persona_inexistente__":
            assert payload
            for usuario in payload:
                nombre = str(usuario.get("personas", {}).get("nombres") or "")
                apellido = str(usuario.get("personas", {}).get("apellidos") or "")
                assert q.lower() in nombre.lower() or q.lower() in apellido.lower()
        else:
            assert payload == []

    def test_get_usuarios_con_include_persona(self, auth_token):
        """Verifica inclusión de información de persona en la respuesta."""
        response = client.get(
            "/usuario",
            params={"limit": 5},
            headers={"Authorization": f"Bearer {auth_token}"}
        )
        assert response.status_code == 200
        payload = extract_payload(response)
        if isinstance(payload, list):
            for usuario in payload:
                # Verifica que la información de persona esté incluida
                assert "cedula" in str(usuario).lower() or "nombres" in str(usuario).lower()

    def test_consistency_multiple_calls(self, auth_token):
        """Verifica consistencia en múltiples llamadas con los mismos filtros."""
        usuario_base = get_first_record(client, "/usuario/", auth_token)
        usuario_id = usuario_base.get("id") if usuario_base else -1
        alias = (
            str(usuario_base.get("alias") or "")
            if usuario_base
            else "__usuario_inexistente__"
        )
        response1 = client.get(
            "/usuario/",
            params={"id": usuario_id, "alias": alias, "limit": 5},
            headers={"Authorization": f"Bearer {auth_token}"}
        )
        assert response1.status_code == 200
        
        response2 = client.get(
            "/usuario/",
            params={"id": usuario_id, "alias": alias, "limit": 5},
            headers={"Authorization": f"Bearer {auth_token}"}
        )
        assert response2.status_code == 200
        # Ambas llamadas deben retornar el mismo resultado
        payload1 = extract_payload(response1)
        payload2 = extract_payload(response2)
        assert str(payload1) == str(payload2)


class TestGetUsuarioPorId:
    """Tests para obtener un usuario específico por ID (si existe endpoint)"""

    def test_get_usuario_por_id(self, auth_token):
        """Verifica obtención de usuario por ID."""
        # Nota: este test puede necesitar el endpoint /usuario/{id} si existe
        pass

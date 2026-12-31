import asyncio
from types import SimpleNamespace

import pytest
from fastapi import HTTPException
from fastapi.security import HTTPAuthorizationCredentials
from fastapi.testclient import TestClient

from src.api.index import app
from src.infraestructura.api import dependencies, usuario_api
from src.infraestructura.config import turso
from src.infraestructura.config.tenant_context import (
    establecer_empresa_actual, obtener_empresa_actual,
    restaurar_empresa_actual)
from src.infraestructura.websockets.connection_manager import ConnectionManager
from src.shared.security.auth_handler import (crear_refresh_token,
                                              crear_token_acceso,
                                              decodificar_token,
                                              hash_refresh_token)

client = TestClient(app)


def test_get_turso_connection_usa_solo_la_empresa_del_contexto(monkeypatch):
    captured = {}
    monkeypatch.setattr(
        turso,
        "get_settings",
        lambda: SimpleNamespace(TURSO_AUTH_TOKEN="server-secret"),
    )
    monkeypatch.setattr(
        turso,
        "obtener_empresa_habilitada",
        lambda id_empresa: SimpleNamespace(
            id=id_empresa,
            database_url="libsql://tenant-a.turso.io",
        ),
    )
    monkeypatch.setattr(
        turso.libsql,
        "connect",
        lambda **kwargs: captured.update(kwargs) or object(),
    )

    context_token = establecer_empresa_actual(17)
    try:
        connection = turso.get_turso_connection()
    finally:
        restaurar_empresa_actual(context_token)

    assert connection is not None
    assert captured == {
        "database": "libsql://tenant-a.turso.io",
        "auth_token": "server-secret",
    }


def test_get_turso_connection_falla_si_no_hay_empresa_activa(monkeypatch):
    monkeypatch.setattr(
        turso,
        "get_settings",
        lambda: SimpleNamespace(TURSO_AUTH_TOKEN="server-secret"),
    )

    with pytest.raises(RuntimeError, match="sin un tenant activo"):
        turso.get_turso_connection()


def test_access_y_refresh_tokens_llevan_tenant_y_tipo():
    access_token = crear_token_acceso(
        {"sub": "7", "id_empresa": 17, "alias": "admin"}
    )
    refresh_token = crear_refresh_token(7, 17, "admin")

    access_claims = decodificar_token(access_token)
    refresh_claims = decodificar_token(refresh_token)

    assert access_claims["token_type"] == "access"
    assert access_claims["id_empresa"] == 17
    assert refresh_claims["token_type"] == "refresh"
    assert refresh_claims["id_empresa"] == 17
    assert refresh_claims["sub"] == "7"
    assert refresh_claims["jti"]
    assert hash_refresh_token(refresh_token) != refresh_token


def test_get_current_user_sostiene_y_limpia_contexto_tenant(monkeypatch):
    async def obtener_usuario(_filtros):
        assert obtener_empresa_actual() == 17
        return [{"id": 7, "estado": 1, "id_rolfk": 3}]

    async def obtener_rol(_filtros):
        assert obtener_empresa_actual() == 17
        return [{"id": 3, "estado": 1, "permisos": []}]

    monkeypatch.setattr(
        dependencies,
        "obtener_empresa_habilitada",
        lambda id_empresa: SimpleNamespace(id=id_empresa),
    )
    monkeypatch.setattr(dependencies, "obtenerUsuarios", obtener_usuario)
    monkeypatch.setattr(dependencies, "obtener_roles", obtener_rol)
    token = crear_token_acceso(
        {"sub": "7", "id_empresa": 17, "alias": "admin"}
    )
    dependency = dependencies.get_current_user(
        HTTPAuthorizationCredentials(scheme="Bearer", credentials=token)
    )

    async def consume_dependency():
        user = await anext(dependency)
        assert user["id_empresa"] == 17
        assert obtener_empresa_actual() == 17
        await dependency.aclose()

    asyncio.run(consume_dependency())
    assert obtener_empresa_actual() is None


def test_login_rechaza_empresa_inexistente_sin_conectar():
    response = client.post(
        "/usuario/login",
        json={"alias": "admin", "contra": "admin", "id_empresa": 999999},
    )

    assert response.status_code == 401
    assert "Empresa inválida" in response.json()["detail"]


def test_refresh_consulta_el_tenant_firmado_y_preserva_en_access(monkeypatch):
    observed_tenant = []

    class RefreshRepository:
        async def find_by_hash(self, token_hash):
            assert token_hash == hash_refresh_token(refresh_token)
            observed_tenant.append(obtener_empresa_actual())
            return {"user_id": 7, "is_revoked": 0}

    monkeypatch.setattr(
        usuario_api,
        "obtener_empresa_habilitada",
        lambda id_empresa: SimpleNamespace(id=id_empresa),
    )
    monkeypatch.setattr(usuario_api, "TursoRefreshTokenRepository", RefreshRepository)
    refresh_token = crear_refresh_token(7, 17, "admin")

    response = client.post(
        "/usuario/refresh",
        params={"refresh_token": refresh_token},
    )

    assert response.status_code == 200
    assert observed_tenant == [17]
    access_claims = decodificar_token(response.json()["access_token"])
    assert access_claims["id_empresa"] == 17
    assert access_claims["token_type"] == "access"


def test_refresh_rechaza_empresa_no_habilitada(monkeypatch):
    monkeypatch.setattr(usuario_api, "obtener_empresa_habilitada", lambda _id: None)
    refresh_token = crear_refresh_token(7, 999999, "admin")

    response = client.post(
        "/usuario/refresh",
        params={"refresh_token": refresh_token},
    )

    assert response.status_code == 401


def test_sockets_con_mismo_local_se_aislan_por_empresa():
    manager = ConnectionManager()

    class FakeWebSocket:
        async def accept(self):
            return None

    first_socket = FakeWebSocket()
    second_socket = FakeWebSocket()

    async def connect_by_tenant():
        first_context = establecer_empresa_actual(17)
        await manager.connect(first_socket, "7")
        restaurar_empresa_actual(first_context)

        second_context = establecer_empresa_actual(23)
        await manager.connect(second_socket, "7")
        assert manager.connection_count("7") == 1
        restaurar_empresa_actual(second_context)

        first_context = establecer_empresa_actual(17)
        assert manager.connection_count("7") == 1
        await manager.disconnect("7", first_socket)
        restaurar_empresa_actual(first_context)

        second_context = establecer_empresa_actual(23)
        assert manager.connection_count("7") == 1
        await manager.disconnect("7", second_socket)
        restaurar_empresa_actual(second_context)

    asyncio.run(connect_by_tenant())


def test_envio_fallido_limpia_socket_del_tenant_correcto():
    manager = ConnectionManager()

    class BrokenWebSocket:
        async def accept(self):
            return None

        async def send_json(self, _payload):
            raise RuntimeError("socket desconectado")

    async def verify_cleanup():
        context_token = establecer_empresa_actual(17)
        await manager.connect(BrokenWebSocket(), "7")
        assert manager.connection_count("7") == 1
        assert await manager.send_print_job("7", {"event": "print_job"}) is False
        assert manager.connection_count("7") == 0
        restaurar_empresa_actual(context_token)

    asyncio.run(verify_cleanup())


@pytest.mark.parametrize(
    "path",
    [
        "/mesa/modelo/entrenar",
        "/venta/modelo/entrenar",
        "/printer/pending/7",
        "/printer/status/7",
    ],
)
def test_lecturas_de_datos_empresariales_requieren_autenticacion(path):
    response = client.get(path)

    assert response.status_code == 401

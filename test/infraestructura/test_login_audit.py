import asyncio
import sqlite3
from datetime import datetime, timedelta
from pathlib import Path
from types import SimpleNamespace

import pytest

from src.infraestructura.models.usuario import Usuario
from src.infraestructura.repositories import (login_attempt_repository,
                                              usuario_repository)
from src.shell.adapters.database import generic_crud
from src.shell.flujo.usuario import procesarLogin as login_module


def _request(headers=None):
    return SimpleNamespace(
        client=SimpleNamespace(host="192.0.2.10"),
        headers=headers or {},
    )


@pytest.mark.asyncio
async def test_password_hash_is_only_included_for_authentication(monkeypatch):
    async def get_user(*args, **kwargs):
        return [{"id": 7, "alias": "test-user", "contra": "stored-hash", "estado": 1}]

    monkeypatch.setattr(usuario_repository, "get", get_user)

    public_result = await usuario_repository.obtenerUsuarios({"alias": "test-user"}, 1, 0)
    auth_result = await usuario_repository.obtenerUsuarios(
        {"alias": "test-user"}, 1, 0, incluir_contra=True
    )

    assert "contra" not in public_result[0]
    assert auth_result[0]["contra"] == "stored-hash"


def test_migration_inserts_audit_event_and_expires_old_events(tmp_path, monkeypatch):
    database_path = tmp_path / "audit.db"
    connection = sqlite3.connect(database_path)
    connection.execute("CREATE TABLE usuarios (id INTEGER PRIMARY KEY)")
    migration = Path("migrations/add_audit_login.sql").read_text(encoding="utf-8")
    connection.executescript(migration)
    connection.executescript(migration)
    connection.close()

    monkeypatch.setattr(
        generic_crud,
        "get_turso_connection",
        lambda: sqlite3.connect(database_path),
    )
    event = {
        "fecha": "2026-11-08T23:00:00+00:00",
        "alias": "test-user",
        "usuario_id": None,
        "resultado": "fail",
        "motivo": "unknown_user",
        "ip": "192.0.2.10",
        "user_agent": "test-agent",
        "request_id": "request-1",
    }

    created = asyncio.run(login_attempt_repository.register_login_event(event))

    assert created["resultado"] == "fail"
    assert "contra" not in created
    with sqlite3.connect(database_path) as connection:
        connection.execute(
            "INSERT INTO audit_login(fecha, alias, resultado, motivo, ip, request_id) "
            "VALUES(datetime('now', '-181 days'), 'old-user', 'fail', 'test', '127.0.0.1', 'old')"
        )
        connection.execute(
            "INSERT INTO audit_login(fecha, alias, resultado, motivo, ip, request_id) "
            "VALUES(datetime('now'), 'new-user', 'fail', 'test', '127.0.0.1', 'new')"
        )
        aliases = connection.execute(
            "SELECT alias FROM audit_login ORDER BY alias"
        ).fetchall()
    assert aliases == [("new-user",), ("test-user",)]


def test_audit_insert_failure_is_raised_with_original_cause(monkeypatch):
    async def failing_insert(table, data):
        raise OSError("database unavailable")

    monkeypatch.setattr(login_attempt_repository, "insert", failing_insert)

    with pytest.raises(RuntimeError, match="No se pudo registrar") as error:
        asyncio.run(
            login_attempt_repository.register_login_event(
                {
                    "alias": "test-user",
                    "resultado": "success",
                    "ip": "192.0.2.10",
                    "request_id": "request-1",
                }
            )
        )

    assert isinstance(error.value.__cause__, OSError)


def test_get_login_attempts_counts_recent_failures_without_mutating_rows(tmp_path, monkeypatch):
    database_path = tmp_path / "attempts.db"
    with sqlite3.connect(database_path) as connection:
        connection.executescript(
            """
            CREATE TABLE audit_login (
                ip TEXT, alias TEXT, resultado TEXT, fecha TEXT
            );
            INSERT INTO audit_login VALUES
                ('192.0.2.10', 'test-user', 'fail', strftime('%Y-%m-%dT%H:%M:%f+00:00', 'now', '-2 minutes')),
                ('192.0.2.10', 'test-user', 'inactive', strftime('%Y-%m-%dT%H:%M:%f+00:00', 'now', '-1 minute')),
                ('192.0.2.10', 'test-user', 'success', strftime('%Y-%m-%dT%H:%M:%f+00:00', 'now'));
            INSERT INTO audit_login VALUES
                ('192.0.2.10', 'test-user', 'fail', strftime('%Y-%m-%dT%H:%M:%f+00:00', 'now', '+30 seconds'));
            """
        )

    monkeypatch.setattr(
        login_attempt_repository,
        "get_turso_connection",
        lambda: sqlite3.connect(database_path),
    )

    attempts = asyncio.run(
        login_attempt_repository.get_login_attempts("192.0.2.10", "test-user")
    )

    assert attempts == {"count": 1}


def test_unknown_user_is_audited_without_password_data(monkeypatch):
    events = []
    monkeypatch.setattr(login_module, "get_login_attempts", _no_attempts)
    monkeypatch.setattr(login_module, "obtenerUsuarios", _no_users)
    monkeypatch.setattr(login_module, "register_login_event", _record(events))

    result = asyncio.run(
        login_module.procesarLogin(
            Usuario(alias=" Test-User ", contra="never-log-this"),
            _request({"user-agent": "x" * 800}),
        )
    )

    assert result == []
    assert len(events) == 1
    assert events[0]["alias"] == "test-user"
    assert events[0]["resultado"] == "fail"
    assert events[0]["motivo"] == "unknown_user"
    assert datetime.fromisoformat(events[0]["fecha"]).utcoffset() == timedelta(0)
    assert events[0]["user_agent"] == "x" * 512
    assert len(events[0]["request_id"]) <= 128
    assert "contra" not in events[0]
    assert "password" not in events[0]


def test_oversized_alias_is_rejected_without_truncating_for_lookup(monkeypatch):
    events = []
    monkeypatch.setattr(login_module, "get_login_attempts", _no_attempts)
    monkeypatch.setattr(login_module, "obtenerUsuarios", _unexpected_user_lookup)
    monkeypatch.setattr(login_module, "register_login_event", _record(events))

    result = asyncio.run(
        login_module.procesarLogin(
            Usuario(alias="a" * 256, contra="password")
        )
    )

    assert result == []
    assert events[0]["resultado"] == "fail"
    assert events[0]["motivo"] == "invalid_alias"
    assert len(events[0]["alias"]) == login_module.MAX_ALIAS_LENGTH


def test_inactive_user_is_audited(monkeypatch):
    events = []
    monkeypatch.setattr(login_module, "get_login_attempts", _no_attempts)
    monkeypatch.setattr(login_module, "obtenerUsuarios", _users({"id": 7, "estado": 0}))
    monkeypatch.setattr(login_module, "register_login_event", _record(events))

    result = asyncio.run(
        login_module.procesarLogin(Usuario(alias="test-user", contra="password"))
    )

    assert result == []
    assert events[0]["resultado"] == "inactive"
    assert events[0]["usuario_id"] == 7


def test_inactive_role_is_audited(monkeypatch):
    events = []

    async def attach_inactive_role(items, *args, **kwargs):
        items[0]["rol"] = {"estado": 0, "permisos": []}
        return items

    monkeypatch.setattr(login_module, "get_login_attempts", _no_attempts)
    monkeypatch.setattr(
        login_module,
        "obtenerUsuarios",
        _users({"id": 7, "estado": 1, "contra": "stored-hash", "id_rolfk": 3}),
    )
    monkeypatch.setattr(login_module, "verify_password", lambda plain, hashed: True)
    monkeypatch.setattr(login_module, "attach_related", attach_inactive_role)
    monkeypatch.setattr(login_module, "register_login_event", _record(events))

    result = asyncio.run(
        login_module.procesarLogin(Usuario(alias="test-user", contra="password"))
    )

    assert result == []
    assert events[0]["resultado"] == "inactive"
    assert events[0]["motivo"] == "inactive_role"
    assert events[0]["usuario_id"] == 7


def test_invalid_password_is_audited(monkeypatch):
    events = []
    monkeypatch.setattr(login_module, "get_login_attempts", _no_attempts)
    monkeypatch.setattr(
        login_module,
        "obtenerUsuarios",
        _users({"id": 8, "estado": 1, "contra": "stored-hash"}),
    )
    monkeypatch.setattr(login_module, "verify_password", lambda plain, hashed: False)
    monkeypatch.setattr(login_module, "register_login_event", _record(events))

    result = asyncio.run(
        login_module.procesarLogin(Usuario(alias="test-user", contra="wrong-password"))
    )

    assert result == []
    assert events[0]["resultado"] == "fail"
    assert events[0]["motivo"] == "invalid_credentials"
    assert events[0]["usuario_id"] == 8
    assert "wrong-password" not in repr(events[0])


def test_blocked_request_is_audited(monkeypatch):
    events = []
    monkeypatch.setattr(login_module, "get_login_attempts", _many_attempts)
    monkeypatch.setattr(login_module, "obtenerUsuarios", _unexpected_user_lookup)
    monkeypatch.setattr(login_module, "register_login_event", _record(events))

    result = asyncio.run(
        login_module.procesarLogin(Usuario(alias="test-user", contra="password"))
    )

    assert result == []
    assert events[0]["resultado"] == "blocked"
    assert events[0]["motivo"] == "rate_limited"


def test_successful_login_is_audited_without_password(monkeypatch):
    events = []
    permissions = [
        {"leer": 1, "permisos": {"nombre": "ventas", "estado": 1}}
    ]

    async def successful_login(*args, **kwargs):
        return [
            {
                "id": 9,
                "alias": "test-user",
                "estado": 1,
                "contra": "stored-hash",
                "id_rolfk": 1,
                "rol": {"estado": 1, "permisos": permissions},
            }
        ]

    async def attach(items, *args, **kwargs):
        return items

    monkeypatch.setattr(login_module, "get_login_attempts", _no_attempts)
    monkeypatch.setattr(login_module, "obtenerUsuarios", successful_login)
    monkeypatch.setattr(login_module, "verify_password", lambda plain, hashed: True)
    monkeypatch.setattr(login_module, "attach_related", attach)
    monkeypatch.setattr(login_module, "register_login_event", _record(events))

    result = asyncio.run(
        login_module.procesarLogin(Usuario(alias="test-user", contra="password"))
    )

    assert result[0]["id"] == 9
    assert result[0]["permisos"] == permissions
    assert "contra" not in result[0]
    assert events[0]["resultado"] == "success"
    assert events[0]["motivo"] == "authenticated"
    assert "password" not in repr(events[0])
    assert "contra" not in events[0]


def test_failed_success_audit_prevents_login_result(monkeypatch):
    async def successful_login(*args, **kwargs):
        return [{
            "id": 9,
            "alias": "test-user",
            "estado": 1,
            "contra": "hash",
            "id_rolfk": 1,
            "rol": {"estado": 1, "permisos": []},
        }]

    async def attach(items, *args, **kwargs):
        return items

    async def register_failure(event):
        assert event["resultado"] == "success"
        raise RuntimeError("audit database unavailable")

    monkeypatch.setattr(login_module, "get_login_attempts", _no_attempts)
    monkeypatch.setattr(login_module, "obtenerUsuarios", successful_login)
    monkeypatch.setattr(login_module, "verify_password", lambda plain, hashed: True)
    monkeypatch.setattr(login_module, "attach_related", attach)
    monkeypatch.setattr(login_module, "register_login_event", register_failure)

    with pytest.raises(RuntimeError, match="audit database unavailable"):
        asyncio.run(
            login_module.procesarLogin(
                Usuario(alias="test-user", contra="password")
            )
        )


async def _no_attempts(*args, **kwargs):
    return {"count": 0}


async def _many_attempts(*args, **kwargs):
    return {"count": 5}


async def _no_users(*args, **kwargs):
    return []


def _users(user):
    async def obtener_usuarios(*args, **kwargs):
        return [dict(user)]

    return obtener_usuarios


def _record(events):
    async def register(event):
        events.append(dict(event))
        return dict(event)

    return register


async def _unexpected_user_lookup(*args, **kwargs):
    raise AssertionError("Blocked login must not query user credentials")



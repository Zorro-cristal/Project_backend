import json

import pytest
from fastapi.testclient import TestClient

from src.api.index import app
from src.infraestructura.api import empresas_login_api

client = TestClient(app)


def _escribir_catalogo(tmp_path, contenido: str):
    path = tmp_path / "empresas.json"
    path.write_text(contenido, encoding="utf-8")
    return path


def test_empresas_login_devuelve_solo_id_y_nombre_y_filtra_deshabilitadas(
    monkeypatch, tmp_path
):
    contenido = [
        {
            "id": "empresa-activa",
            "nombre": "Empresa Activa",
            "estado": 1,
            "database_url": "libsql://privado.turso.io",
            "auth_token": "no-debe-exponerse",
        },
        {
            "id": "empresa-inactiva",
            "nombre": "Empresa Inactiva",
            "estado": 0,
            "database_url": "libsql://privado-inactivo.turso.io",
        },
    ]
    path = _escribir_catalogo(tmp_path, json.dumps(contenido))
    monkeypatch.setattr(empresas_login_api, "EMPRESAS_JSON_PATH", path)

    response = client.get("/empresas_login")

    assert response.status_code == 200
    assert response.json() == [
        {"id": "empresa-activa", "nombre": "Empresa Activa"}
    ]
    assert set(response.json()[0]) == {"id", "nombre"}
    assert "privado.turso.io" not in response.text
    assert "no-debe-exponerse" not in response.text


def test_empresas_login_requiere_archivo_de_configuracion(monkeypatch, tmp_path):
    monkeypatch.setattr(
        empresas_login_api, "EMPRESAS_JSON_PATH", tmp_path / "ausente.json"
    )

    response = client.get("/empresas_login")

    assert response.status_code == 500
    assert response.json()["detail"] == (
        "El archivo de configuración de empresas no existe."
    )


@pytest.mark.parametrize(
    "contenido",
    [
        "{json-invalido",
        json.dumps([{"id": "incompleta", "estado": 1}]),
        json.dumps(
            [
                {
                    "id": "estado-invalido",
                    "nombre": "Empresa",
                    "estado": 2,
                    "database_url": "libsql://privado.turso.io",
                }
            ]
        ),
    ],
)
def test_empresas_login_rechaza_archivo_o_registros_invalidos(
    monkeypatch, tmp_path, contenido
):
    path = _escribir_catalogo(tmp_path, contenido)
    monkeypatch.setattr(empresas_login_api, "EMPRESAS_JSON_PATH", path)

    response = client.get("/empresas_login")

    assert response.status_code == 500
    assert response.json()["detail"] == "La configuración de empresas es inválida."
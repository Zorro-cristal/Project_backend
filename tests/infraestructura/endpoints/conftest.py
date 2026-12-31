import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../../../')))

import pytest
from fastapi.testclient import TestClient

from src.api.index import fastapi_app as app
from src.configs.settings import get_settings

# Inicializa el cliente de prueba
client = TestClient(app)


@pytest.fixture(scope="session")
def auth_token(empresa_id):
    """Obtiene un token de acceso simulando login como admin."""
    settings = get_settings()
    if not settings.TURSO_AUTH_TOKEN:
        raise AssertionError("Faltan credenciales de Turso en configuración.")

    # Simula login para obtener el token
    response = client.post("/usuario/login", json={
        "alias": "admin",
        "contra": "admin",
        "id_empresa": empresa_id,
    })
    
    if response.status_code != 200:
        raise AssertionError(
            f"Fallo en el login administrativo (status {response.status_code}): "
            f"{response.text}"
        )
        
    message = response.json()
    return message["access_token"]


def extract_payload(response):
    """Extrae el payload de una respuesta, manejando diferentes formatos."""
    data = response.json()
    return data.get('message') if isinstance(data, dict) and 'message' in data else data


def get_first_record(client, endpoint, auth_token):
    response = client.get(
        endpoint,
        params={"limit": 1},
        headers={"Authorization": f"Bearer {auth_token}"},
    )
    assert response.status_code == 200, response.json()
    payload = extract_payload(response)
    assert isinstance(payload, list), payload
    return payload[0] if payload else None


def assert_read_permission(response, module):
    if response.status_code == 403:
        raise AssertionError(
            f"El rol de prueba no tiene permiso de leer el módulo '{module}': "
            f"{response.json()}"
        )
    assert response.status_code == 200

import pytest
from fastapi.testclient import TestClient

from src.api.index import app
from src.configs.settings import get_settings

# Inicializa el cliente de prueba
client = TestClient(app)

def extract_payload(response):
    data = response.json()
    return data.get('message') if isinstance(data, dict) and 'message' in data else data

def test_get_timbrados(auth_token, limit=5, offset=0):
    response = client.get(
        "/timbrado",
        params={"limit": limit, "offset": offset},
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    assert response.status_code == 200
    payload = extract_payload(response)
    assert payload is not None

def test_get_egresos(auth_token, limit=5, offset=0):
    response = client.get(
        "/egreso",
        params={"limit": limit, "offset": offset},
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    assert response.status_code == 200
    payload = extract_payload(response)
    assert payload is not None

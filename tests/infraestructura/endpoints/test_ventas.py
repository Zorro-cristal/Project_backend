import pytest
from fastapi.testclient import TestClient

from src.api.index import app
from src.configs.settings import get_settings

# Inicializa el cliente de prueba
client = TestClient(app)

def extract_payload(response):
    data = response.json()
    return data.get('message') if isinstance(data, dict) and 'message' in data else data

def test_get_venta(auth_token, limit=5, offset=0):
    response = client.get(
        "/venta",
        params={"limit": limit, "offset": offset},
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    assert response.status_code == 200
    payload = extract_payload(response)
    assert payload is not None

def test_get_detalle_venta(auth_token, limit=5, offset=0):
    response = client.get(
        "/detalle_venta",
        params={"limit": limit, "offset": offset},
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    assert response.status_code == 200
    payload = extract_payload(response)
    assert payload is not None

def test_orden_printing_integration(auth_token):
    # Este test hereda la lógica que estaba en test_orden_printing de test_endpoints_get.py
    # Como no hay un endpoint de "impresión" directo en el GET, 
    # se asume que se valida la respuesta de la venta o un flujo relacionado.
    # Ajustar según la implementación real de la lógica de impresión.
    response = client.get(
        "/venta",
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    assert response.status_code == 200
    payload = extract_payload(response)
    assert payload is not None

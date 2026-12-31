"""
Tests para el endpoint /producto - listado de productos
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


class TestGetProductos:
    """Tests para GET /producto - listado y filtrado de productos"""

    def test_get_productos_sin_filtros(self, auth_token):
        """Verifica que se obtiene la lista de productos con paginación."""
        response = client.get(
            "/producto",
            params={"limit": 5, "offset": 0},
            headers={"Authorization": f"Bearer {auth_token}"}
        )
        assert response.status_code == 200
        payload = extract_payload(response)
        assert isinstance(payload, list) or payload is not None

    def test_get_productos_con_limit(self, auth_token):
        """Verifica el límite de registros en la paginación."""
        response = client.get(
            "/producto",
            params={"limit": 3, "offset": 0},
            headers={"Authorization": f"Bearer {auth_token}"}
        )
        assert response.status_code == 200
        payload = extract_payload(response)
        if isinstance(payload, list):
            assert len(payload) <= 3

    def test_get_productos_con_offset(self, auth_token):
        """Verifica el desplazamiento en la paginación."""
        response = client.get(
            "/producto",
            params={"limit": 5, "offset": 10},
            headers={"Authorization": f"Bearer {auth_token}"}
        )
        assert response.status_code == 200
        payload = extract_payload(response)
        if isinstance(payload, list):
            assert len(payload) <= 5

    def test_get_productos_con_nombre(self, auth_token):
        """Verifica filtrado por nombre del producto."""
        producto_base = get_first_record(client, "/producto/", auth_token)
        nombre_buscado = (
            str(producto_base.get("nombre") or "")
            if producto_base
            else "__producto_inexistente__"
        )
        response = client.get(
            "/producto/",
            params={"nombre": nombre_buscado, "limit": 10},
            headers={"Authorization": f"Bearer {auth_token}"}
        )
        assert response.status_code == 200
        payload = extract_payload(response)
        assert isinstance(payload, list)
        if producto_base:
            assert payload
            for producto in payload:
                nombre = str(producto.get("nombre", "") or "")
                assert nombre_buscado.lower() in nombre.lower()
        else:
            assert payload == []

    def test_get_productos_con_es_comida(self, auth_token):
        """Verifica filtrado por tipo (comida/bebida)."""
        response = client.get(
            "/producto",
            params={"es_comida": "true", "limit": 10},
            headers={"Authorization": f"Bearer {auth_token}"}
        )
        assert response.status_code == 200
        payload = extract_payload(response)
        if isinstance(payload, list):
            for producto in payload:
                es_comida = str(producto.get("es_comida", "") or "")
                assert es_comida.lower() in {"true", "1", "t", "s", "si"}

    def test_get_productos_con_incluye_categorias(self, auth_token):
        """Verifica inclusión de información de categoría."""
        response = client.get(
            "/producto",
            params={"limit": 5},
            headers={"Authorization": f"Bearer {auth_token}"}
        )
        assert response.status_code == 200
        payload = extract_payload(response)
        if isinstance(payload, list):
            for producto in payload:
                # Verifica que la información de categoría esté incluida
                categoria = producto.get("categoria")
                assert categoria is not None

    def test_get_productos_con_incluye_precios(self, auth_token):
        """Verifica que detalles incluya sus precios solo cuando se solicita."""
        response = client.get(
            "/producto",
            params={"include": "detallesProducto", "limit": 5},
            headers={"Authorization": f"Bearer {auth_token}"}
        )
        assert response.status_code == 200
        payload = extract_payload(response)
        if isinstance(payload, list):
            for producto in payload:
                detalles = producto.get("detalles_producto")
                assert isinstance(detalles, list)
                for detalle in detalles:
                    assert isinstance(detalle.get("precios"), list)

    def test_get_productos_sin_include_no_incluye_detalles(self, auth_token):
        response = client.get(
            "/producto",
            params={"limit": 5},
            headers={"Authorization": f"Bearer {auth_token}"}
        )
        assert response.status_code == 200
        payload = extract_payload(response)
        if isinstance(payload, list):
            for producto in payload:
                assert producto.get("categoria") is not None
                assert "detalles_producto" not in producto
                assert "precios" not in producto

    def test_get_producto_por_id_siempre_incluye_categoria_detalles_y_precios(self, auth_token):
        producto_base = get_first_record(client, "/producto/", auth_token)
        producto_id = producto_base.get("id") if producto_base else -1
        response = client.get(
            f"/producto/{producto_id}",
            params={"include": "detallesProducto"},
            headers={"Authorization": f"Bearer {auth_token}"}
        )
        assert response.status_code == 200
        producto = extract_payload(response)
        if not producto_base:
            assert producto is None
            return
        assert producto is not None
        assert producto.get("categoria") is not None
        assert isinstance(producto.get("detalles_producto"), list)
        for detalle in producto["detalles_producto"]:
            assert isinstance(detalle.get("precios"), list)

    def test_get_producto_por_id_sin_include_no_incluye_detalles(self, auth_token):
        producto_base = get_first_record(client, "/producto/", auth_token)
        producto_id = producto_base.get("id") if producto_base else -1
        response = client.get(
            f"/producto/{producto_id}",
            headers={"Authorization": f"Bearer {auth_token}"}
        )
        assert response.status_code == 200
        producto = extract_payload(response)
        if not producto_base:
            assert producto is None
            return
        assert producto is not None
        assert producto.get("categoria") is not None
        assert "detalles_producto" not in producto

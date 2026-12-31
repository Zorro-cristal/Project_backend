"""
Tests para el endpoint /marca - listado de marcas de productos
"""
import pytest
from fastapi.testclient import TestClient

from src.api.index import app
from src.configs.settings import get_settings
from tests.infraestructura.endpoints.conftest import extract_payload, get_first_record

client = TestClient(app)


"""
Tests para el endpoint /marca - listado de marcas
"""
import pytest
from fastapi.testclient import TestClient

from src.api.index import app
from src.configs.settings import get_settings

client = TestClient(app)


class TestGetMarcas:
    """Tests para GET /marca - listado y filtrado de marcas"""

    def test_get_marcas_sin_filtros(self, auth_token):
        """Verifica que se obtiene la lista de marcas con paginación."""
        response = client.get(
            "/marca",
            params={"limit": 4, "offset": 0},
            headers={"Authorization": f"Bearer {auth_token}"}
        )
        assert response.status_code == 200
        payload = extract_payload(response)
        assert payload is not None

    def test_get_marcas_con_limit(self, auth_token):
        """Verifica el límite de registros en la paginación."""
        response = client.get(
            "/marca",
            params={"limit": 2, "offset": 0},
            headers={"Authorization": f"Bearer {auth_token}"}
        )
        assert response.status_code == 200
        payload = extract_payload(response)
        if isinstance(payload, list):
            assert len(payload) <= 2

    def test_get_marcas_con_filtro_q(self, auth_token):
        """Verifica filtrado por q en marcas."""
        response = client.get(
            "/marca",
            params={"q": "Coca", "limit": 10},
            headers={"Authorization": f"Bearer {auth_token}"}
        )
        assert response.status_code == 200
        payload = extract_payload(response)
        if isinstance(payload, list):
            for marca in payload:
                assert "Coca" in str(marca.get("nombre") or "").lower()


class TestGetMarcas:
    """Tests para GET /marca - listado y filtrado de marcas"""

    def test_get_marcas_sin_filtros(self, auth_token):
        """Verifica que se obtiene la lista de marcas con paginación."""
        response = client.get(
            "/marca",
            params={"limit": 5, "offset": 0},
            headers={"Authorization": f"Bearer {auth_token}"}
        )
        assert response.status_code == 200
        payload = extract_payload(response)
        assert isinstance(payload, list) or payload is not None

    def test_get_marcas_con_limit(self, auth_token):
        """Verifica el límite de registros en la paginación."""
        response = client.get(
            "/marca",
            params={"limit": 3, "offset": 0},
            headers={"Authorization": f"Bearer {auth_token}"}
        )
        assert response.status_code == 200
        payload = extract_payload(response)
        if isinstance(payload, list):
            assert len(payload) <= 3

    def test_get_marcas_con_offset(self, auth_token):
        """Verifica el desplazamiento en la paginación."""
        response = client.get(
            "/marca",
            params={"limit": 5, "offset": 10},
            headers={"Authorization": f"Bearer {auth_token}"}
        )
        assert response.status_code == 200
        payload = extract_payload(response)
        if isinstance(payload, list):
            assert len(payload) <= 5

    def test_get_marcas_con_nombre(self, auth_token):
        """Verifica filtrado por nombre de marca."""
        marca_base = get_first_record(client, "/marca/", auth_token)
        nombre = (
            str(marca_base.get("nombre") or "")
            if marca_base
            else "__marca_inexistente__"
        )
        response = client.get(
            "/marca/",
            params={"nombre": nombre, "limit": 10},
            headers={"Authorization": f"Bearer {auth_token}"}
        )
        assert response.status_code == 200
        payload = extract_payload(response)
        assert isinstance(payload, list)
        if marca_base:
            assert payload
            for marca in payload:
                assert nombre.lower() in str(marca.get("nombre") or "").lower()
        else:
            assert payload == []

    def test_get_marcas_con_estado(self, auth_token):
        """Verifica filtrado por estado, un campo disponible en la tabla."""
        marca_base = get_first_record(client, "/marca/", auth_token)
        estado = marca_base.get("estado", 1) if marca_base else 1
        response = client.get(
            "/marca/",
            params={"estado": estado, "mostrar_inactivo": 1, "limit": 10},
            headers={"Authorization": f"Bearer {auth_token}"}
        )
        assert response.status_code == 200
        payload = extract_payload(response)
        assert isinstance(payload, list)
        if marca_base:
            assert payload
            for marca in payload:
                assert marca.get("estado") == estado
        else:
            assert payload == []

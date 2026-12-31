"""
Tests para el endpoint /proveedor - listado de proveedores
"""
import pytest
from fastapi.testclient import TestClient

from src.api.index import app
from src.configs.settings import get_settings
from tests.infraestructura.endpoints.conftest import extract_payload, get_first_record

client = TestClient(app)


"""
Tests para el endpoint /proveedor - listado de proveedores
"""
import pytest
from fastapi.testclient import TestClient

from src.api.index import app
from src.configs.settings import get_settings

client = TestClient(app)


class TestGetProveedores:
    """Tests para GET /proveedor - listado y filtrado de proveedores"""

    def test_get_proveedor_sin_filtros(self, auth_token):
        """Verifica que se obtiene la lista de proveedores con paginación."""
        response = client.get(
            "/proveedor",
            params={"limit": 5, "offset": 0},
            headers={"Authorization": f"Bearer {auth_token}"}
        )
        assert response.status_code == 200
        payload = extract_payload(response)
        assert payload is not None

    def test_get_proveedor_con_limit(self, auth_token):
        """Verifica el límite de registros en la paginación."""
        response = client.get(
            "/proveedor",
            params={"limit": 3, "offset": 0},
            headers={"Authorization": f"Bearer {auth_token}"}
        )
        assert response.status_code == 200
        payload = extract_payload(response)
        if isinstance(payload, list):
            assert len(payload) <= 3

    def test_get_proveedor_con_filtro_q(self, auth_token):
        """Verifica filtrado por q en proveedores."""
        response = client.get(
            "/proveedor",
            params={"q": "Coca", "limit": 10},
            headers={"Authorization": f"Bearer {auth_token}"}
        )
        assert response.status_code == 200
        payload = extract_payload(response)
        if isinstance(payload, list):
            for prov in payload:
                nombre_prov = str(prov.get("nombre") or "")
                assert "Coca" in nombre_prov.lower()



class TestGetProveedores:
    """Tests para GET /proveedor - listado y filtrado de proveedores"""

    def test_get_proveedor_sin_filtros(self, auth_token):
        """Verifica que se obtiene la lista de proveedores con paginación."""
        response = client.get(
            "/proveedor",
            params={"limit": 5, "offset": 0},
            headers={"Authorization": f"Bearer {auth_token}"}
        )
        assert response.status_code == 200
        payload = extract_payload(response)
        assert payload is not None

    def test_get_proveedor_con_limit(self, auth_token):
        """Verifica el límite de registros en la paginación."""
        response = client.get(
            "/proveedor",
            params={"limit": 3, "offset": 0},
            headers={"Authorization": f"Bearer {auth_token}"}
        )
        assert response.status_code == 200
        payload = extract_payload(response)
        if isinstance(payload, list):
            assert len(payload) <= 3

    def test_get_proveedor_con_offset(self, auth_token):
        """Verifica el desplazamiento en la paginación."""
        response = client.get(
            "/proveedor",
            params={"limit": 5, "offset": 10},
            headers={"Authorization": f"Bearer {auth_token}"}
        )
        assert response.status_code == 200
        payload = extract_payload(response)
        if isinstance(payload, list):
            assert len(payload) <= 5

    def test_get_proveedor_con_nombre(self, auth_token):
        """Verifica búsqueda por nombre o razón social del proveedor."""
        proveedor_base = get_first_record(client, "/proveedor/", auth_token)
        persona = (proveedor_base or {}).get("personas") or {}
        valor_busqueda = (
            (proveedor_base or {}).get("razon_social")
            or persona.get("nombres")
            or persona.get("apellidos")
        )
        termino = str(valor_busqueda).split()[0] if valor_busqueda else "__proveedor_inexistente__"
        response = client.get(
            "/proveedor/",
            params={"q": termino, "limit": 10},
            headers={"Authorization": f"Bearer {auth_token}"}
        )
        assert response.status_code == 200
        payload = extract_payload(response)
        assert isinstance(payload, list)
        if proveedor_base and valor_busqueda:
            assert payload
            for proveedor in payload:
                persona = proveedor.get("personas") or {}
                texto_proveedor = " ".join(
                    str(value or "")
                    for value in (
                        proveedor.get("razon_social"),
                        persona.get("nombres"),
                        persona.get("apellidos"),
                    )
                )
                assert str(termino).lower() in texto_proveedor.lower()
        else:
            assert payload == []

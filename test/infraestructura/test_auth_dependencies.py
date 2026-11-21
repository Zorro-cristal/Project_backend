import asyncio

import pytest
from fastapi import FastAPI, HTTPException
from fastapi.security import HTTPAuthorizationCredentials
from fastapi.testclient import TestClient


def _load_dependencies(monkeypatch):
    monkeypatch.setenv("SECRET_KEY", "test-secret-key")
    from src.infraestructura.api import dependencies

    return dependencies


def test_current_user_uses_fresh_role_permissions(monkeypatch):
    dependencies = _load_dependencies(monkeypatch)

    async def get_user(*args, **kwargs):
        return [
            {
                "id": 9,
                "estado": 1,
                "id_rolfk": 3,
                "permisos": [{"nombre": "ventas", "leer": 0}],
            }
        ]

    async def get_role(*args, **kwargs):
        return [
            {
                "id": 3,
                "estado": 1,
                "permisos": [
                    {"leer": 1, "permisos": {"nombre": "ventas", "estado": 1}}
                ],
            }
        ]

    monkeypatch.setattr(dependencies, "decodificar_token", lambda token: {"sub": "9"})
    monkeypatch.setattr(dependencies, "obtener_usuarios", get_user)
    monkeypatch.setattr(dependencies, "obtener_roles", get_role)
    credentials = HTTPAuthorizationCredentials(scheme="Bearer", credentials="token")

    current_user = asyncio.run(dependencies.get_current_user(credentials))
    authorized_user = asyncio.run(
        dependencies.permiso_requerido("ventas", "leer")(current_user)
    )

    assert authorized_user["permisos"][0]["leer"] == 1
    assert current_user["permisos"][0]["permisos"]["nombre"] == "ventas"


def test_current_user_rejects_inactive_role(monkeypatch):
    dependencies = _load_dependencies(monkeypatch)

    async def get_user(*args, **kwargs):
        return [{"id": 9, "estado": 1, "id_rolfk": 3}]

    async def get_role(*args, **kwargs):
        return [{"id": 3, "estado": 0, "permisos": []}]

    monkeypatch.setattr(dependencies, "decodificar_token", lambda token: {"sub": "9"})
    monkeypatch.setattr(dependencies, "obtener_usuarios", get_user)
    monkeypatch.setattr(dependencies, "obtener_roles", get_role)
    credentials = HTTPAuthorizationCredentials(scheme="Bearer", credentials="token")

    with pytest.raises(HTTPException) as error:
        asyncio.run(dependencies.get_current_user(credentials))

    assert error.value.status_code == 401


def test_catalog_read_permissions_authorize_roles_tables_and_locations(monkeypatch):
    dependencies = _load_dependencies(monkeypatch)
    from src.infraestructura.api import local_api, mesa_api, rol_api

    app = FastAPI()
    app.include_router(rol_api.router, prefix="/rol")
    app.include_router(mesa_api.router, prefix="/mesa")
    app.include_router(local_api.router, prefix="/local")

    async def get_roles(*args, **kwargs):
        return []

    async def get_mesas(*args, **kwargs):
        return []

    async def get_locales(*args, **kwargs):
        return []

    monkeypatch.setattr(rol_api, "obtener_roles", get_roles)
    monkeypatch.setattr(mesa_api, "obtener_mesas", get_mesas)
    monkeypatch.setattr(local_api, "obtener_locales", get_locales)

    client = TestClient(app)
    for path, module in (
        ("/rol/", "Roles"),
        ("/mesa/", "Mesas"),
        ("/local/", "Locales"),
    ):
        app.dependency_overrides[dependencies.get_current_user] = lambda module=module: {
            "id": 9,
            "permisos": [
                {
                    "leer": 1,
                    "permisos": {"nombre": module, "estado": 1},
                }
            ],
        }

        response = client.get(path)

        assert response.status_code == 200, response.text


def test_product_creation_accepts_catalog_permission_name(monkeypatch):
    dependencies = _load_dependencies(monkeypatch)
    from src.infraestructura.api import producto_api

    app = FastAPI()
    app.include_router(producto_api.router, prefix="/producto")
    app.dependency_overrides[dependencies.get_current_user] = lambda: {
        "id": 9,
        "permisos": [
            {
                "crear": 1,
                "permisos": {"nombre": "Productos", "estado": 1},
            }
        ],
    }

    async def create_product(payload):
        return {"id": 42, "actualizado_por": payload["actualizado_por"]}

    monkeypatch.setattr(producto_api, "crear_producto", create_product)
    response = TestClient(app).post(
        "/producto/",
        json={
            "nombre": "Producto de prueba",
            "impuesto": 10,
            "pesable": False,
            "costeo": 1,
            "unidad_medida": "unidad",
            "id_categoriafk": 1,
            "id_marcafk": 1,
        },
    )

    assert response.status_code == 200
    assert response.json() == {
        "message": {"id": 42, "actualizado_por": 9},
    }


def test_product_creation_rejects_missing_category_or_brand(monkeypatch):
    dependencies = _load_dependencies(monkeypatch)
    from src.infraestructura.api import producto_api
    from src.infraestructura.services.producto_service import (
        ProductoReferenciaInvalida,
    )

    app = FastAPI()
    app.include_router(producto_api.router, prefix="/producto")
    app.dependency_overrides[dependencies.get_current_user] = lambda: {
        "id": 9,
        "permisos": [
            {
                "crear": 1,
                "permisos": {"nombre": "Productos", "estado": 1},
            }
        ],
    }

    async def create_product(payload):
        raise ProductoReferenciaInvalida("No existe la categoría con id 99.")

    monkeypatch.setattr(producto_api, "crear_producto", create_product)
    response = TestClient(app).post(
        "/producto/",
        json={
            "nombre": "Producto de prueba",
            "impuesto": 10,
            "pesable": False,
            "costeo": 1,
            "unidad_medida": "unidad",
            "id_categoriafk": 99,
            "id_marcafk": 1,
        },
    )

    assert response.status_code == 400
    assert response.json() == {
        "detail": "No existe la categoría con id 99.",
    }


@pytest.mark.parametrize(
    ("categorias", "marcas", "error"),
    [
        ([], [{"id": 1}], "No existe la categoría con id 99."),
        ([{"id": 99}], [], "No existe la marca con id 88."),
    ],
)
def test_product_creation_validates_foreign_keys(
    monkeypatch, categorias, marcas, error
):
    from src.infraestructura.services import producto_service

    async def get_categories(**kwargs):
        return categorias

    async def get_brands(**kwargs):
        return marcas

    monkeypatch.setattr(producto_service, "obtenerCategoria", get_categories)
    monkeypatch.setattr(producto_service, "obtenerMarca", get_brands)

    with pytest.raises(producto_service.ProductoReferenciaInvalida, match=error):
        asyncio.run(
            producto_service.crear_producto(
                {
                    "nombre": "Producto de prueba",
                    "impuesto": 10,
                    "pesable": False,
                    "costeo": 1,
                    "unidad_medida": "unidad",
                    "id_categoriafk": 99,
                    "id_marcafk": 88,
                }
            )
        )
import asyncio

import pytest

from src.infraestructura.config.tenant_context import (
    establecer_empresa_actual, restaurar_empresa_actual)
from src.shell.adapters.database import generic_crud
from src.shell.adapters.database.generic_crud import _filter_sql

# ============================================================
# PRUEBAS DE FUNCIONALIDAD (usando datos de bdd.sql)
# ============================================================


@pytest.fixture(autouse=True)
def empresa_de_prueba(empresa_id):
    token = establecer_empresa_actual(empresa_id)
    yield
    restaurar_empresa_actual(token)

def test_get_usuario_con_rol_includes():
    """Verifica que el include de roles funcione correctamente con datos reales."""

    results = asyncio.run(generic_crud.get(
        "usuarios",
        filters={"id": 1},
        joins=[{
            "table": "roles",
            "foreign_key": "id_rolfk",
            "primary_key": "id",
            "type": "LEFT",
            "source_table": "usuarios",
            "result_key": "rol",
            "columns": {"nombre": "nombre_rol", "observacion": "observacion"}
        }]
    ))

    assert len(results) == 1
    assert results[0]["alias"] == "admin"
    assert results[0]["rol"]["nombre_rol"] == "Admin"
    assert results[0]["rol"]["observacion"] == "Acceso Total"


def test_get_productos_con_categoria_includes():
    """Verifica inclusión de categorías y múltiples filtros."""

    results = asyncio.run(generic_crud.get(
        "productos",
        filters={"id": 1, "estado": 1},
        joins=[{
            "table": "categorias",
            "foreign_key": "id_categoriafk",
            "primary_key": "id",
            "type": "LEFT",
            "source_table": "productos",
            "result_key": "categoria",
            "columns": {"nombre": "nombre_cat", "descripcion": "descripcion_cat"}
        }]
    ))

    assert len(results) == 1
    assert results[0]["nombre"] == "Basic"
    assert results[0]["categoria"]["nombre_cat"] == "Hamburguesas"
    assert results[0]["categoria"]["descripcion_cat"] == "Hamburguesas clásicas y especiales de línea simple"


def test_get_locales_simple():
    """Prueba básica de get con un solo registro."""

    results = asyncio.run(generic_crud.get("locales", filters={"id": 1}))

    assert len(results) == 1
    assert results[0]["nombre"] == "Central"


def test_consistency_multiple_calls():
    """Prueba la consistencia de un endpoint con múltiples llamadas."""

    # Primera llamada
    res1 = asyncio.run(generic_crud.get("usuarios", filters={"id": 1, "alias": "admin"}))
    assert len(res1) == 1
    assert res1[0]["alias"] == "admin"

    # Segunda llamada con el mismo filtro
    res2 = asyncio.run(generic_crud.get("usuarios", filters={"id": 1, "alias": "admin"}))
    assert len(res2) == 1
    assert res2[0]["alias"] == "admin"

    # Tercera llamada sin filtros para obtener todos los usuarios
    all_users = asyncio.run(generic_crud.get("usuarios", filters={}))
    assert len(all_users) == 1
    assert all_users[0]["alias"] == "admin"


def test_get_personas_directo():
    """Verifica que la lectura de personas funciona correctamente."""

    resultados = asyncio.run(generic_crud.get("personas", filters={"cedula": 4360067}))
    assert len(resultados) == 1
    assert resultados[0]["nombres"] == "Alejandro"
    assert resultados[0]["apellidos"] == "Alvarez"


def test_get_clientes_incluye_persona():
    """Verifica inclusión de personas en clientes."""

    resultados = asyncio.run(generic_crud.get(
        "clientes",
        filters={"id": 1},
        joins=[{
            "table": "personas",
            "foreign_key": "id_personafk",
            "primary_key": "cedula",
            "type": "LEFT",
            "source_table": "clientes",
            "result_key": "persona",
            "columns": {
                "nombres": "nombre_persona",
                "apellidos": "apellido_persona"
            }
        }]
    ))

    assert len(resultados) == 1
    assert resultados[0]["id"] == 1
    assert resultados[0]["persona"]["nombre_persona"] == "Cliente"
    assert resultados[0]["persona"]["apellido_persona"] == "Ocasional"


def test_filter_sql_usuario_por_alias():
    """Prueba filtro exacto de usuario por alias."""
    clauses, values = _filter_sql("usuarios", {"alias": "admin"})
    assert clauses == ['"usuarios"."alias" = ?']
    assert values == ["admin"]


def test_get_vendedores_con_usuario():
    """Verifica inclusión de usuarios en vendedores."""

    resultados = asyncio.run(generic_crud.get(
        "vendedores",
        filters={"id": 1},
        joins=[{
            "table": "usuarios",
            "foreign_key": "id_usuariofk",
            "primary_key": "id",
            "type": "LEFT",
            "source_table": "vendedores",
            "result_key": "usuario",
            "columns": {"alias": "alias_usuario", "estado": "estado_usuario"}
        }]
    ))

    assert len(resultados) == 1
    assert resultados[0]["usuario"]["alias_usuario"] == "admin"



from unittest.mock import AsyncMock, patch

import pytest

from src.infraestructura.api.vendedor_api import obtenerVendedoresApi
from src.infraestructura.repositories.vendedor_repository import obtenerVendedor
from src.shell.adapters.database.generic_crud import _filter_sql

# Mock data based on user request
TARGET_RECORD = {
    "id": 1,
    "salario": 1500000.0,
    "comision": None,
    "cod_num": "00001",
    "estado": 1,
    "fecha_creado": "2026-10-22T01:09:17.505322+00:00",
    "id_usuariofk": 2,
    "usuarios": {
        "alias": "test",
        "estado": 1,
        "id_rolfk": 2,
        "id_personafk": 123,
        "personas": {
            "cedula": 123,
            "nombres": "test",
            "apellidos": "test",
            "telefono": None
        }
    }
}

@pytest.mark.asyncio
@patch("src.infraestructura.api.vendedor_api.obtener_vendedores")
async def test_vendedor_filtro_q_id(mock_obtener):
    """Prueba filtrado por ID (numérico) usando q."""
    # Cuando el filtro es '1', debe retornar el registro objetivo
    mock_obtener.side_effect = lambda filtros, columnas='*', limite=100, offset=0: \
        [TARGET_RECORD] if filtros.get("__filtro_compuesto") == (
            "personas.cedula LIKE ? OR vendedores.id LIKE ?", ("%1%", "%1%")
        ) else []

    result = await obtenerVendedoresApi(q="1")
    assert len(result["message"]) == 1
    assert result["message"][0]["id"] == 1

@pytest.mark.asyncio
@patch("src.infraestructura.api.vendedor_api.obtener_vendedores")
async def test_vendedor_filtro_q_cedula(mock_obtener):
    """Prueba filtrado por Cédula (numérico) usando q."""
    # Cuando el filtro es '123', debe retornar el registro objetivo
    mock_obtener.side_effect = lambda filtros, columnas='*', limite=100, offset=0: \
        [TARGET_RECORD] if filtros.get("__filtro_compuesto") == (
            "personas.cedula LIKE ? OR vendedores.id LIKE ?", ("%123%", "%123%")
        ) else []

    result = await obtenerVendedoresApi(q="123")
    assert len(result["message"]) == 1
    assert result["message"][0]["usuarios"]["personas"]["cedula"] == 123

@pytest.mark.asyncio
@patch("src.infraestructura.api.vendedor_api.obtener_vendedores")
async def test_vendedor_filtro_q_nombres(mock_obtener):
    """Prueba filtrado por Nombres (texto) usando q."""
    # Cuando el filtro es 'test', debe retornar el registro objetivo
    mock_obtener.side_effect = lambda filtros, columnas='*', limite=100, offset=0: \
        [TARGET_RECORD] if filtros.get("__filtro_compuesto") == (
            "personas.nombres LIKE ? OR personas.apellidos LIKE ?", ("%test%", "%test%")
        ) else []

    result = await obtenerVendedoresApi(q="test")
    assert len(result["message"]) == 1
    assert result["message"][0]["usuarios"]["personas"]["nombres"] == "test"

@pytest.mark.asyncio
@patch("src.infraestructura.api.vendedor_api.obtener_vendedores")
async def test_vendedor_filtro_q_apellidos(mock_obtener):
    """Prueba filtrado por Apellidos (texto) usando q."""
    # Cuando el filtro es 'test', debe retornar el registro objetivo
    mock_obtener.side_effect = lambda filtros, columnas='*', limite=100, offset=0: \
        [TARGET_RECORD] if filtros.get("__filtro_compuesto") == (
            "personas.nombres LIKE ? OR personas.apellidos LIKE ?", ("%test%", "%test%")
        ) else []

    result = await obtenerVendedoresApi(q="test")
    assert len(result["message"]) == 1
    assert result["message"][0]["usuarios"]["personas"]["apellidos"] == "test"

@pytest.mark.asyncio
@patch("src.infraestructura.api.vendedor_api.obtener_vendedores")
async def test_vendedor_filtro_q_no_match(mock_obtener):
    """Prueba que no devuelva nada si el filtro no coincide."""
    mock_obtener.side_effect = lambda filtros, columnas='*', limite=100, offset=0: []

    result = await obtenerVendedoresApi(q="no_existe")
    assert len(result["message"]) == 0


def test_filtro_compuesto_usa_parametros_sql():
    filtros = {
        "__filtro_compuesto": (
            "personas.cedula LIKE ? OR vendedores.id LIKE ?",
            ("%123%", "%123%"),
        )
    }

    clauses, values = _filter_sql("vendedores", filtros)

    assert clauses == ["(personas.cedula LIKE ? OR vendedores.id LIKE ?)"]
    assert values == ["%123%", "%123%"]


@pytest.mark.asyncio
@patch("src.infraestructura.repositories.vendedor_repository.get", new_callable=AsyncMock)
async def test_vendedor_repository_join_usuario_y_persona(mock_get):
    await obtenerVendedor()

    joins = mock_get.await_args.kwargs["joins"]
    assert joins == [
        {
            "table": "usuarios",
            "foreign_key": "id_usuariofk",
            "primary_key": "id",
            "type": "LEFT",
        },
        {
            "table": "personas",
            "source_table": "usuarios",
            "foreign_key": "id_personafk",
            "primary_key": "cedula",
            "type": "LEFT",
        },
    ]

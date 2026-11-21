from unittest.mock import AsyncMock, patch

import pytest

from src.infraestructura.api.usuario_api import obtenerUsuariosApi
from src.infraestructura.repositories.usuario_repository import obtenerUsuarios
from src.shell.adapters.database.generic_crud import _filter_sql


@pytest.mark.asyncio
@patch("src.infraestructura.api.usuario_api.obtener_usuarios", new_callable=AsyncMock)
async def test_usuario_filtro_q_numerico_busca_id_y_cedula(mock_obtener):
    await obtenerUsuariosApi(q="123")

    filtros = mock_obtener.await_args.args[0]
    assert filtros["__filtro_compuesto"] == (
        "usuarios.id LIKE ? OR personas.cedula LIKE ?",
        ("%123%", "%123%"),
    )


@pytest.mark.asyncio
@patch("src.infraestructura.api.usuario_api.obtener_usuarios", new_callable=AsyncMock)
async def test_usuario_filtro_q_textual_busca_nombres_y_apellidos(mock_obtener):
    await obtenerUsuariosApi(q="Ana Maria")

    filtros = mock_obtener.await_args.args[0]
    assert filtros["__filtro_compuesto"] == (
        "personas.nombres LIKE ? OR personas.apellidos LIKE ?",
        ("%Ana%Maria%", "%Ana%Maria%"),
    )


def test_filtro_compuesto_de_usuario_se_parametriza():
    filtros = {
        "__filtro_compuesto": (
            "usuarios.id LIKE ? OR personas.cedula LIKE ?",
            ("%123%", "%123%"),
        )
    }

    clauses, values = _filter_sql("usuarios", filtros)

    assert clauses == ["(usuarios.id LIKE ? OR personas.cedula LIKE ?)"]
    assert values == ["%123%", "%123%"]


@pytest.mark.asyncio
@patch("src.infraestructura.repositories.usuario_repository.get", new_callable=AsyncMock)
async def test_usuario_repository_une_personas_para_busqueda(mock_get):
    await obtenerUsuarios({}, 100, 0)

    assert mock_get.await_args.kwargs["joins"] == [
        {
            "table": "personas",
            "foreign_key": "id_personafk",
            "primary_key": "cedula",
            "type": "LEFT",
        }
    ]

from unittest.mock import AsyncMock, patch

import pytest

from src.infraestructura.repositories.permiso_repository import \
    PermisoRepositoryImpl


@pytest.mark.asyncio
@patch("src.infraestructura.repositories.permiso_repository.get", new_callable=AsyncMock)
async def test_tiene_permiso_retorna_true_para_modulo_y_accion_activos(mock_get):
    mock_get.return_value = [
        {
            "id_rolfk": 7,
            "id_permisofk": 11,
            "leer": True,
            "crear": False,
            "editar": False,
            "eliminar": False,
            "permisos": {"id": 11, "nombre": "Usuarios", "estado": 1},
        }
    ]

    repo = PermisoRepositoryImpl()

    assert await repo.tiene_permiso(7, "Usuarios", "leer") is True

from unittest.mock import AsyncMock, patch

import pytest

from src.infraestructura.repositories.permiso_repository import \
    PermisoRepositoryImpl


@pytest.mark.asyncio
@patch(
    "src.infraestructura.repositories.permiso_repository.obtenerPermisosPorRol",
    new_callable=AsyncMock,
)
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


@pytest.mark.asyncio
@patch(
    "src.infraestructura.repositories.permiso_rol_repository.get",
    new_callable=AsyncMock,
)
async def test_obtener_permisos_por_rol_carga_permisos_sin_relacion_automatica(mock_get):
    mock_get.side_effect = [
        [{"id_permisofk": 11, "id_rolfk": 7, "leer": 1}],
        [{"id": 11, "nombre": "Usuarios", "estado": 1}],
    ]

    from src.infraestructura.repositories.permiso_rol_repository import (
        obtenerPermisosPorRol,
    )

    permisos = await obtenerPermisosPorRol(7)

    assert permisos == [
        {
            "id_permisofk": 11,
            "id_rolfk": 7,
            "leer": 1,
            "permisos": {"id": 11, "nombre": "Usuarios", "estado": 1},
        }
    ]


@pytest.mark.asyncio
@patch(
    "src.infraestructura.services.rol_service.obtenerPermisosPorRol",
    new_callable=AsyncMock,
)
@patch(
    "src.infraestructura.services.rol_service.obtenerRol",
    new_callable=AsyncMock,
)
async def test_obtener_roles_expone_los_permisos_activos(mock_get_role, mock_get_permissions):
    mock_get_role.return_value = [{"id": 7, "estado": 1}]
    mock_get_permissions.return_value = [
        {
            "id_permisofk": 11,
            "id_rolfk": 7,
            "leer": 1,
            "permisos": {"id": 11, "nombre": "Usuarios", "estado": 1},
        }
    ]

    from src.infraestructura.services.rol_service import obtener_roles

    roles = await obtener_roles({"id": 7})

    assert roles[0]["permisos"][0]["permisos"]["nombre"] == "Usuarios"
    assert roles[0]["permisos"][0]["leer"] == 1

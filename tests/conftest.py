import pytest

from src.configs.empresas import cargar_empresas


def pytest_addoption(parser):
    parser.addoption(
        "--empresa-id",
        action="store",
        default=None,
        help="ID de la empresa para los tests (por defecto, la empresa Pruebas).",
    )


@pytest.fixture(scope="session")
def empresa_id(pytestconfig):
    requested_id = pytestconfig.getoption("--empresa-id")

    try:
        empresas = cargar_empresas()
    except (OSError, ValueError) as exc:
        raise pytest.UsageError(
            "No se pudo cargar la configuración de empresas para los tests."
        ) from exc

    if requested_id is None:
        empresa = next(
            (
                item for item in empresas
                if item.nombre.casefold() == "pruebas" and item.estado == 1
            ),
            None,
        )
    else:
        empresa = next(
            (
                item for item in empresas
                if str(item.id) == requested_id and item.estado == 1
            ),
            None,
        )

    if empresa is None:
        selection = "Pruebas" if requested_id is None else requested_id
        raise pytest.UsageError(
            f"No existe una empresa habilitada para los tests con ID/nombre "
            f"'{selection}'."
        )

    return empresa.id

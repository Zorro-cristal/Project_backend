from pathlib import Path

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from src.configs.empresas import EmpresaConfig, cargar_empresas

router = APIRouter()
EMPRESAS_JSON_PATH = Path(__file__).resolve().parents[3] / "empresas.json"


class EmpresaLoginResponse(BaseModel):
    id: str | int
    nombre: str


def _leer_empresas() -> list[EmpresaConfig]:
    try:
        return cargar_empresas(EMPRESAS_JSON_PATH)
    except FileNotFoundError as exc:
        raise HTTPException(
            status_code=500,
            detail="El archivo de configuración de empresas no existe.",
        ) from exc
    except (OSError, UnicodeDecodeError) as exc:
        raise HTTPException(
            status_code=500,
            detail="No se pudo leer la configuración de empresas.",
        ) from exc

    except ValueError as exc:
        raise HTTPException(
            status_code=500,
            detail="La configuración de empresas es inválida.",
        ) from exc


@router.get(
    "/empresas_login",
    response_model=list[EmpresaLoginResponse],
    summary="Listar empresas disponibles para iniciar sesión",
)
async def listar_empresas_login() -> list[EmpresaLoginResponse]:
    empresas = _leer_empresas()
    return [
        EmpresaLoginResponse(id=empresa.id, nombre=empresa.nombre)
        for empresa in empresas
        if empresa.estado == 1
    ]
import json
from pathlib import Path

from pydantic import (BaseModel, ConfigDict, StrictInt, StrictStr, TypeAdapter,
                      ValidationError, field_validator)

EMPRESAS_JSON_PATH = Path(__file__).resolve().parents[2] / "empresas.json"


class EmpresaConfig(BaseModel):
    model_config = ConfigDict(strict=True, extra="ignore")

    id: StrictStr | StrictInt
    nombre: StrictStr
    estado: StrictInt
    database_url: StrictStr

    @field_validator("id", "nombre", "database_url")
    @classmethod
    def validar_valor_no_vacio(cls, value: str | int) -> str | int:
        if isinstance(value, str) and not value.strip():
            raise ValueError("El campo no puede estar vacío.")
        return value

    @field_validator("estado")
    @classmethod
    def validar_estado(cls, value: int) -> int:
        if value not in (0, 1):
            raise ValueError("El estado debe ser 0 o 1.")
        return value


def cargar_empresas(path: Path = EMPRESAS_JSON_PATH) -> list[EmpresaConfig]:
    contenido = json.loads(path.read_text(encoding="utf-8"))
    empresas = TypeAdapter(list[EmpresaConfig]).validate_python(contenido)
    ids = [empresa.id for empresa in empresas]
    if len(ids) != len(set(ids)):
        raise ValueError("Hay identificadores de empresa duplicados.")
    return empresas


def obtener_empresa_habilitada(id_empresa: str | int) -> EmpresaConfig | None:
    return next(
        (
            empresa
            for empresa in cargar_empresas()
            if empresa.id == id_empresa and empresa.estado == 1
        ),
        None,
    )
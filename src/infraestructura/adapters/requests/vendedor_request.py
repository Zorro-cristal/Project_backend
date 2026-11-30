from typing import Optional

from pydantic import BaseModel, ConfigDict


class VendedorRequest(BaseModel):
    salario: float
    comision: Optional[float] = None
    estado: Optional[int] = 1
    cod_num: Optional[str] = None
    id_usuariofk: Optional[int] = None

    model_config = ConfigDict(validate_by_name=True)


class VendedorUpdateRequest(BaseModel):
    salario: Optional[float] = None
    comision: Optional[float] = None
    estado: Optional[int] = None
    cod_num: Optional[str] = None
    id_usuariofk: Optional[int] = None

    model_config = ConfigDict(validate_by_name=True)


class VendedorUpdateRequest(BaseModel):
    salario: Optional[float] = None
    comision: Optional[float] = None
    estado: Optional[int] = None
    cod_num: Optional[str] = None
    id_usuariofk: Optional[int] = None

    model_config = ConfigDict(validate_by_name=True)

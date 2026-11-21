from typing import Optional

from pydantic import BaseModel


class ClienteRequest(BaseModel):
    nombre: str
    cedula: str
    telefono: Optional[str] = None
    direccion: Optional[str] = None
    estado: int= 1
    descripcion: Optional[str]= None
    
    class Config:
        validate_by_name = True

class ClienteUpdateRequest(BaseModel):
    nombre: Optional[str]= None
    cedula: Optional[str]= None
    telefono: Optional[str]= None
    direccion: Optional[str]= None
    estado: Optional[int]= None
    descripcion: Optional[str]= None
    
    class Config:
        validate_by_name = True
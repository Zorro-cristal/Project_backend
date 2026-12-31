import hashlib
import secrets
from datetime import datetime, timedelta, timezone
from typing import Optional

from fastapi import HTTPException
from jose import JWTError, jwt

from src.configs.settings import get_settings

settings = get_settings()

def crear_token_acceso(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    to_encode = data.copy()
    to_encode["token_type"] = "access"
    if expires_delta:
        # Usamos datetime.now(timezone.utc) para crear un objeto timezone-aware en UTC
        expire = datetime.now(timezone.utc) + expires_delta
    else:
        expire = datetime.now(timezone.utc) + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)

def crear_refresh_token(
    user_id: int,
    id_empresa: str | int,
    alias: str,
) -> str:
    expire = datetime.now(timezone.utc) + timedelta(
        minutes=settings.REFRESH_TOKEN_EXPIRE_MINUTES
    )
    return jwt.encode(
        {
            "sub": str(user_id),
            "id_empresa": id_empresa,
            "alias": alias,
            "token_type": "refresh",
            "jti": secrets.token_urlsafe(24),
            "exp": expire,
        },
        settings.SECRET_KEY,
        algorithm=settings.ALGORITHM,
    )


def hash_refresh_token(token: str) -> str:
    return hashlib.sha256(token.encode("utf-8")).hexdigest()

def decodificar_token(token: str):
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        return payload
    except JWTError as e:
        # En lugar de retornar None, lanzamos una HTTPException 401 para que FastAPI la maneje correctamente.
        raise HTTPException(status_code=401, detail=f"Token inválido o expirado: {str(e)}")
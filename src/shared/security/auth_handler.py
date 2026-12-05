from datetime import datetime, timedelta
from typing import Optional

from jose import JWTError, jwt

from src.configs.settings import get_settings

settings = get_settings()

from datetime import datetime, timedelta
from typing import Optional

from jose import JWTError, jwt

from src.configs.settings import get_settings

settings = get_settings()

def crear_token_acceso(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)

def crear_refresh_token(user_id: int) -> str:
    import secrets

    # Generamos un token opaco para el Refresh Token
    return secrets.token_urlsafe(48)

def decodificar_token(token: str):
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        return payload
    except JWTError as e:
        # En lugar de retornar None, lanzamos un ValueError para que el middleware/dependencia 
        # pueda capturarlo y lanzar la excepción correcta (Unauthorized).
        raise ValueError(f"Token inválido o expirado: {str(e)}")
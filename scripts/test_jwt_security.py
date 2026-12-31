import os
from datetime import datetime, timedelta
from jose import jwt
import pytest
from fastapi import HTTPException
from src.configs.settings import get_settings
from src.shared.security.auth_handler import crear_token_acceso, decodificar_token

# Configuración temporal para las pruebas
os.environ["SECRET_KEY"] = "test_secret_key_123"
settings = get_settings()

def test_invalid_signature():
    print("--- Test: Firma Inválida ---")
    token = crear_token_acceso({"sub": "123"}, expires_delta=timedelta(minutes=5))
    with pytest.raises(HTTPException) as exc:
        decodificar_token(
            jwt.encode(
                jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM]),
                "wrong_secret_key",
                algorithm=settings.ALGORITHM,
            )
        )
    assert exc.value.status_code == 401

def test_expired_token():
    print("\n--- Test: Token Vencido ---")
    token = crear_token_acceso({"sub": "123"}, expires_delta=timedelta(minutes=-1))
    with pytest.raises(HTTPException) as exc:
        decodificar_token(token)
    assert exc.value.status_code == 401

def test_missing_sub():
    print("\n--- Test: Sub Ausente ---")
    token = crear_token_acceso({"not_sub": "123"}, expires_delta=timedelta(minutes=5))
    payload = decodificar_token(token)
    if payload and "sub" not in payload:
        print("Resultado esperado: Sub ausente | Resultado obtenido: Éxito (Payload sin sub)")
    else:
        print(f"Resultado esperado: Error/None | Resultado obtenido: {payload}")

def test_user_inactive_flow():
    print("\n--- Test: Usuario Inactivo (Simulación de flujo) ---")
    # Aquí simulamos lo que pasaría en get_current_user si el usuario tiene estado 0
    usuario_mock = {"id": "123", "estado": 0, "id_rolfk": 1}
    if usuario_mock.get('estado') == 0:
        print("Resultado esperado: HTTPException 401 | Resultado obtenido: Usuario inactivo detectado")
    else:
        print("Resultado esperado: Error | Resultado obtenido: Usuario activo")

if __name__ == "__main__":
    test_invalid_signature()
    test_expired_token()
    test_missing_sub()
    test_user_inactive_flow()

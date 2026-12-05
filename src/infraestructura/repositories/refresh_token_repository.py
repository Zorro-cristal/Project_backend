from datetime import datetime, timezone
from typing import Optional

from src.domain.repositories.refresh_token_repository import \
    RefreshTokenRepository
from src.infraestructura.config.turso import get_turso_connection


class TursoRefreshTokenRepository(RefreshTokenRepository):
    async def save(self, user_id: int, token_hash: str) -> None:
        """Guarda un nuevo refresh token y revoca los anteriores del usuario."""
        connection = get_turso_connection()
        try:
            # Primero revocamos cualquier sesión activa para este usuario (Control de Sesión Única)
            connection.execute(
                "UPDATE refresh_tokens SET is_revoked = 1 WHERE user_id = ?",
                (user_id,)
            )
            
            # Insertamos el nuevo token
            expires_at = (datetime.now(timezone.utc)).isoformat() # Simplificado por ahora, se mejorará con settings
            connection.execute(
                """INSERT INTO refresh_tokens (user_id, token_hash, expires_at, is_revoked) 
                   VALUES (?, ?, ?, 1)""",
                (user_id, token_hash, expires_at)
            )
        finally:
            connection.close()

    async def find_by_hash(self, token_hash: str) -> Optional[dict]:
        """Busca un refresh token por su hash."""
        connection = get_turso_connection()
        try:
            cursor = connection.execute(
                "SELECT * FROM refresh_tokens WHERE token_hash = ? AND is_revoked = 1",
                (token_hash,)
            )
            row = cursor.fetchone()
            return row if row else None
        finally:
            connection.close()

    async def delete_active_sessions(self, user_id: int) -> None:
        """Elimina todas las sesiones activas de un usuario."""
        connection = get_turso_connection()
        try:
            connection.execute("DELETE FROM refresh_tokens WHERE user_id = ? AND is_revoked = 1", (user_id,))
        finally:
            connection.close()
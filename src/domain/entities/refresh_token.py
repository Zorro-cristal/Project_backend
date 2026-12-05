from dataclasses import dataclass
from datetime import datetime
from typing import Optional


@dataclass
class RefreshToken:
    id: Optional[int] = None
    user_id: int = 0
    token_hash: str = ""
    expires_at: datetime = datetime.now()
    is_revoked: bool = False
    fecha_creado: datetime = datetime.now()

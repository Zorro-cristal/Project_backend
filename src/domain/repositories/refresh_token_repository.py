from abc import ABC, abstractmethod
from typing import Optional


class RefreshTokenRepository(ABC):
    @abstractmethod
    async def save(
        self,
        user_id: int,
        token_hash: str,
        expires_at: str,
    ) -> None:
        pass

    @abstractmethod
    async def find_by_hash(self, token_hash: str) -> Optional[dict]:
        pass

    @abstractmethod
    async def delete_active_sessions(self, user_id: int) -> None:
        pass

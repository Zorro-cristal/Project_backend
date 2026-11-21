from typing import Any, Dict, List

from fastapi import WebSocket


class WebSocketAdapter:
    """Adaptador para la gestión de conexiones WebSocket."""

    def __init__(self, connection_manager):
        self.connection_manager = connection_manager

    async def connect(self, websocket: WebSocket, id_local: str) -> None:
        await websocket.accept()
        self.connection_manager.connect(websocket, id_local)

    async def disconnect(self, id_local: str) -> None:
        self.connection_manager.disconnect(id_local)

    async def send_print_job(self, id_local: str, payload: Dict[str, Any]) -> bool:
        return self.connection_manager.send_print_job(id_local, payload)

    def is_connected(self, id_local: str) -> bool:
        return self.connection_manager.is_connected(id_local)

    async def send_notification(self, id_local: str, notification: Dict[str, Any]) -> None:
        # El ConnectionManager actual no tiene un método async para enviar notificaciones 
        # que use el adapter, pero lo usaremos aquí.
        self.connection_manager.send_notification(id_local, notification)

from typing import Any, Awaitable, Callable, Dict


class ProcessPrintAckUseCase:
    """Caso de uso para procesar la confirmación de impresión (ACK)."""

    def __init__(
        self,
        update_order_service: Callable[..., Awaitable[Dict[str, Any]]],
    ) -> None:
        self.update_order_service = update_order_service

    async def execute(self, ack_data: Dict[str, Any]) -> None:
        job_id = ack_data.get("job_id")
        if not job_id:
            return

        status = ack_data.get("status", "FALLO")
        error_message = ack_data.get("error_message")

        if status == "SUCCESS":
            updates = {
                "estado_impresion": "IMPRESO",
                "last_print_error": None,
            }
        else:
            updates = {
                "estado_impresion": "FALLO",
                "last_print_error": error_message or "Fallo reportado por el cliente",
            }

        await self.update_order_service(updates, job_id)

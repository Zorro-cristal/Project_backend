from typing import Any, Dict

from ..services.print_service import actualizarOrden


class ProcessPrintAckUseCase:
    """Caso de uso para procesar la confirmación de impresión (ACK)."""

    def __init__(self) -> None:
        # In a real hexagonal architecture, this would be injected via a port/repository
        pass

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

        await actualizarOrden(updates, job_id)

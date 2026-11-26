from typing import Any


async def validar_fk_existente(
    fk_value: Any,
    fetch_func,
    fetch_filter_name: str = "id",
    error_message: str | None = None,
) -> None:
    """Valida que una clave foranea referencie un registro existente."""
    if fk_value is None:
        return

    registros = await fetch_func({fetch_filter_name: [fk_value]})
    if not registros:
        raise ValueError(error_message or f"Referencia invalida: {fk_value}")

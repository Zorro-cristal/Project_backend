from contextvars import ContextVar, Token

EmpresaId = str | int

_empresa_actual: ContextVar[EmpresaId | None] = ContextVar(
    "empresa_actual", default=None
)


def obtener_empresa_actual() -> EmpresaId | None:
    return _empresa_actual.get()


def establecer_empresa_actual(id_empresa: EmpresaId) -> Token[EmpresaId | None]:
    return _empresa_actual.set(id_empresa)


def restaurar_empresa_actual(token: Token[EmpresaId | None]) -> None:
    _empresa_actual.reset(token)
# Pending Migration Tasks

## Purpose

Migrate the project incrementally to the hexagonal architecture already used in
`src/domain/`, `src/application/` and `src/infraestructura/`. Preserve current
behavior and public interfaces unless a change is explicitly requested.

## Instructions for the coding AI

1. Work on **one module or one clearly related task per run**. Do not migrate the
   whole project at once. If no task is specified, choose the first unchecked
   task in this document.
2. Before editing, inspect the target files, their callers, existing tests and
   the equivalent implementation in `ventas`. Reuse existing code and patterns.
3. Implement only the selected task. Do not create files or abstractions unless
   inspection shows they are needed.
4. Keep business rules in the Domain or Application layer. Keep persistence in
   repository implementations and external integrations in adapters.
5. Preserve API behavior, data formats and backward compatibility. **Do not
   change financial calculations, installment rules or payment flows.**
6. Before deleting or moving code, find its callers and replace or update them.
   Never remove a service, repository or SQL file based only on its name.
7. Run the smallest relevant tests. Mark a checkbox complete only when the
   implementation and verification are both done.
8. In the final response, report: files changed, behavior preserved or changed,
   tests run and any remaining unchecked work. Do not claim unverified work.

## Architecture rules

- Repository contracts (ports) belong in `src/domain/repositories/`.
- Use cases depend on domain contracts through constructor injection; they must
  not import infrastructure implementations.
- Repository implementations belong in `src/infraestructura/repositories/`
  and handle persistence and data mapping.
- External services and protocols belong in
  `src/infraestructura/adapters/`.
- Pure business rules belong in the Domain or Application layer, not in
  infrastructure services, shell utilities or standalone scripts.
- `src/shared/utils/` contains technical utilities only. Validation that
  enforces business rules belongs in the Domain or Application layer.
- Use the existing spelling `infraestructura` in paths; do not create a
  parallel `infrastructure` directory.

## Migration tasks

### 1. Compras y cuotas

- [x] Add ports in `src/domain/repositories/` for:
  - `compra_repository.py`
  - `cuota_compra_repository.py`
  - `detalle_compra_repository.py`
  - `precio_repository.py`
  - `ingrediente_repository.py`
- [x] Refactor `application/use_cases/compras/` to depend on those ports.
- [x] Move quota business calculations out of infrastructure services into an
  appropriate Domain service or use case. Preserve existing calculation results.
- [x] Add or update implementations in
  `src/infraestructura/repositories/`.
- [x] Move purchase-related third-party integrations to
  `src/infraestructura/adapters/`.
- [x] Add a Supabase Storage adapter at
  `src/infraestructura/adapters/supabase_storage_adapter.py` if no reusable
  adapter already exists.
- [x] Add a Timbrado adapter at
  `src/infraestructura/adapters/timbrado_adapter.py` if no reusable adapter
  already exists.
- [ ] After updating all callers and tests, remove obsolete services:
  - `src/infraestructura/services/cuota_compra_service.py`
  - [x] `src/infraestructura/services/detalle_compra_service.py`
  - [x] `src/infraestructura/services/pago_compra_service.py`

### 2. Usuarios y seguridad

- [x] Add or update ports in `src/domain/repositories/` for:
  - `usuario_repository.py`
  - `permiso_repository.py`
  - `rol_repository.py`
- [x] Reuse the existing `src/domain/repositories/producto_repository.py`;
  do not create a duplicate.
- [x] Refactor login, registration and permission checks to depend on
  repository ports.
- [x] Keep JWT handling and provider-specific authentication in
  `src/infraestructura/adapters/`.
- [x] Add or update repository implementations in
  `src/infraestructura/repositories/`.
- [ ] After updating all callers and tests, remove obsolete services:
  - `src/infraestructura/services/permiso_service.py`
  - `src/infraestructura/services/permiso_rol_service.py`
  - `src/infraestructura/services/usuario_service.py`

### 3. Predicciones (ventas y mesas)

- [x] Add ports in `src/domain/repositories/` for:
  - `prediccion_ventas_repository.py`
  - `prediccion_mesas_repository.py`
  - `cuota_venta_repository.py`
- [x] Route prediction requests through the appropriate ports.
- [x] Move model loading and inference details to
  `src/infraestructura/adapters/`.
- [ ] After updating all callers and tests, remove obsolete services:
  - `src/infraestructura/services/prediccion_ventas_service.py`
  - `src/infraestructura/services/prediccion_mesas_service.py`

### 4. WebSockets

- [x] Identify WebSocket connection and protocol-management code in
  `src/infraestructura/websockets/`.
- [x] Move external-protocol connection management to an adapter where needed.
- [x] Route messages that trigger business behavior through use cases or Domain
  services; keep transport handling out of business rules.

### 5. Scripts and ML audit

- [x] Review `scripts/train_sales_model.py`. Move reusable business rules or
  data preparation into the appropriate Domain or Application component.
- [x] Review `scripts/migrar_actualizado_por.py` and
  `scripts/propagar_actualizado_por.py` for business rules that should run
  through the application layer.
- [x] Keep standalone scripts as entry points; do not move their orchestration
  or command-line behavior into the Domain.

### 6. Shell and utilities

- [x] Review `src/shell/utils.py` and move business validation to the Domain or
  Application layer.
- [x] Keep `src/shared/utils/` limited to technical, business-rule-free helpers.
- [x] Move external integration code found in `src/shell/adapters/` to
  `src/infraestructura/adapters/`, updating imports and callers.

### 7. Final cleanup

- [ ] Move domain-specific exceptions to the Domain layer and map them to
  infrastructure or API errors at the appropriate boundary.
- [ ] Remove a legacy service only after confirming that no use case, API,
  script or test still depends on it.
- [ ] Remove an unused repository implementation only after checking all
  Application-layer wiring and callers.
- [ ] Remove obsolete imports from `src/api/` and `main.py`.
- [ ] Move an SQL file to `legacy_migrations/` only after confirming it is not
  part of the active migration or deployment process.
- [ ] Run relevant tests after cleanup and resolve regressions caused by the
  migration.

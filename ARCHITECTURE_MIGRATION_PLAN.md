# Architecture Migration Plan: Hexagonal Architecture Convergence

This document outlines the incremental plan to migrate the current project structure toward a clean Hexagonal Architecture. The primary goal is to decouple business logic from infrastructure details while preserving all existing behaviors and financial calculations.

## 1. Core Principles & Constraints
- **Dependency Inversion**: Application layer must depend on Domain abstractions (Ports), not Infrastructure implementations.
- **No Business Logic in Infra**: Services in `infraestructura/services` should only handle technical concerns (e.g., sending an email, calling a specific 3rd party API).
- **Preservation**: No changes to financial logic, installment rules, or payment flows.
- **Incrementalism**: Changes will be made module by module, starting with `ventas`.

---

## 2. Module Analysis: Ventas (Priority 1)

### Current State
- **Use Cases**: `src/application/use_cases/ventas/`
- **Violations**: Use cases directly import and call services from `src/infraestructura/services/` (e.g., `cuota_venta_service`, `pago_venta_service`).
- **Responsibility Leak**: Business rules for quotas and payments are currently trapped in the infrastructure layer.

### Target Architecture
```text
src/
├── domain/
│   ├── entities/           # Venta, Cliente (Pure objects)
│   ├── repositories/       # Ports: VentaRepository, CuotaRepository, DetalleRepository
│   └── services/           # Pure Business Logic: QuotaCalculator, PaymentValidator
├── application/
│   └── use_cases/          # Orchestrators: CrearVentaUseCase (Calls Repository Ports)
└── infraestructura/
    ├── adapters/           # External Clients: TimbradoClient, SupabaseStorageAdapter
    ├── repositories/       # Implementations: VentaRepositoryImpl (Turso), etc.
    └── services/           # Technical helpers only
```

### Migration Steps & Risk Assessment

| Step | Description | Risk | Priority |
| :--- | :--- | :--- | :--- |
| **1. Define Ports** | Create abstract base classes for `CuotaRepository` and `DetalleRepository` in `src/domain/repositories/`. | Low | High |
| **2. Extract Logic** | Move quota calculation logic from `cuota_venta_service.py` to a new domain service or the Use Case itself. | Medium | High |
| **3. Dependency Injection** | Refactor `CrearVentaUseCase` to accept Repository interfaces in its constructor instead of importing infrastructure services. | Medium | High |
| **4. Adapter Creation** | Move 3rd party logic (Timbrado) into an adapter in `infraestructura/adapters/`. | Low | Medium |
| **5. Implementation Mapping** | Update `VentaRepositoryImpl` to ensure it handles all necessary data mapping without leaking domain knowledge. | Low | Medium |

---

## 3. General Project Migration Roadmap (High Level)

### Phase 1: Foundation (Low Risk)
- [ ] Standardize Repository naming conventions across all modules.
- [ ] Create `src/infraestructura/adapters` for external integrations (Supabase, Timbrado).
- [ ] Audit `shared/utils` to ensure no business logic is hidden there.

### Phase 2: Module Migration (Medium Risk)
- [ ] **Ventas** (Current Priority)
- [ ] **Compras**
- [ ] **Usuarios / Seguridad**
- [ ] **Predicciones**

### Phase 3: Cleanup & Optimization (Low Risk)
- [ ] Remove legacy service files from `infraestructura/services`.
- [ ] Delete unused repository implementations.
- [ ] Finalize documentation and naming consistency.

---

## 4. Cleanup Instructions (Post-Migration)

Once a module is fully migrated, the following actions must be taken to remove dead code:

1.  **Remove Legacy Services**: Delete files in `src/infraestructura/services/` that have been replaced by Repository Ports or Domain Services (e.g., `cuota_venta_service.py`, `pago_venta_service.py`).
2.  **Prune Repositories**: Remove any repository implementations in `src/infraestructura/repositories/` that are no longer referenced by the Application layer.
3.  **Remove Dead Imports**: Use a tool or manual review to remove unused imports in `main.py` and other entry points.
4.  **Delete Obsolete Files**: Any `.sql` files used only for legacy migrations should be moved to a `/legacy_migrations` folder or deleted if no longer needed.

---

## 5. Migration Examples

### Before (Current)
```python
# src/application/use_cases/ventas/crear_venta_use_case.py
from src.infraestructura.services.cuota_venta_service import crear_cuotas_para_venta

class CrearVentaUseCase:
    async def ejecutar(self, payload):
        # ... logic ...
        await crear_cuotas_para_venta(venta) # DIRECT INFRASTRUCTURE CALL
```

### After (Target)
```python
# src/application/use_cases/ventas/crear_venta_use_case.py
from src.domain.repositories.venta_repository import VentaRepository
from src.domain.repositories.cuota_repository import CuotaRepository

class CrearVentaUseCase:
    def __init__(self, venta_repo: VentaRepository, cuota_repo: CuotaRepository):
        self.venta_repo = venta_repo
        self.cuota_repo = cuota_repo

    async def ejecutar(self, payload):
        # ... logic ...
        await self.cuota_repo.guardar_cuotas(venta) # PORT CALL
```

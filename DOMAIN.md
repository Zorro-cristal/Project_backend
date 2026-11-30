## Mandatory Domain References
- Before modifying productos, detalles_producto code, read: /skill/producto.md
- Before modifying ventas, detalles_venta, cuotas_venta, pagos_venta code, read: /skill/venta.md
- Before creating new CRUDs for entities read: /skill/crear_crud.md

## Stocks
- Every product entry create a stock record
- Available stock is calculated with (stocks.cant_mostrador + stocks.cant_deposito - stocks.cant_reservado)
- Sales reserve stock before completion.
- Multiple stock records may exist for the same product.
- Reserved quantities must be reflected in cant_reservado.
- Reservations reduce available stock.
- When a order change status to complete, the cant_reservado need be decrease

## Permisos
- Users inherit permissions from their assigned role.
- API endpoints must validate permissions before executing business logic.

### Credit Operations
- Installment balances are calculated from payment history.
- FIFO logic must be preserved.
- Payments must not modify historical installment records.
- Calculated balances must not be persisted.
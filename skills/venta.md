### ASrchitecture
Venta
├─ DetalleVenta
│  └─ DetalleProducto
├─ CuotaVenta
└─ PagoVenta

### Rules
- Sale details store the products and prices sold at the time of the transaction.
- Payments must be preserved as historical records.
- Credit balances are calculated using payment records and installment records.
- Balance calculations must never use persisted balance values.
- Purchases follow the same credit and payment logic as sales.

### Architecture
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
 - Sale numeric codes follow the `xxx-xxx-xxxxxxx` format (`<branch_code>-<seller_code>-<sale_number>`), padded with leading zeros (`3-3-6` digits), complete with 0 all camps.
- Sequence numbers are retrieved from `secuencias_venta` by matching branch code and seller code, formatting the current sequence number as a 5-digit string.
- Upon finalizing a sale, the corresponding sequence record in `secuencias_venta` is incremented by `1` (`last_number + 1`).
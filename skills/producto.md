### Architecture
Producto
├─ DetalleProducto
│  ├─ Stock
│  └─ Precio
└─ Ingrediente
   └─ Producto

### Rules
- ProductDetail records generate stock records.
- Stock records represent inventory movements and historical inventory.
- Multiple stock records may exist for the same product.
- Price records store regular and promotional prices.
- Promotional prices may include an expiration date.
- Food products may contain ingredients.
- Ingredients reference other products.
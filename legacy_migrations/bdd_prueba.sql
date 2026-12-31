PRAGMA foreign_keys = OFF;

-- ============================================================
-- 0. LIMPIEZA DE TABLAS (Idempotente)
-- ============================================================
DELETE FROM pagos_venta;
DELETE FROM cuotas_venta;
DELETE FROM detalle_venta;
DELETE FROM ventas;
DELETE FROM secuencias_venta;
DELETE FROM timbrados;
DELETE FROM pagos_compra;
DELETE FROM cuotas_compra;
DELETE FROM detalle_compra;
DELETE FROM compras;
DELETE FROM ordenes;
DELETE FROM reservas;
DELETE FROM mesas;
DELETE FROM cajas;
DELETE FROM vendedores;
DELETE FROM stocks;
DELETE FROM detalles_precio;
DELETE FROM precios;
DELETE FROM detalles_producto;
DELETE FROM productos;
DELETE FROM categorias;
DELETE FROM proveedores;

DELETE FROM clientes WHERE id > 1;
DELETE FROM locales WHERE id > 1;
DELETE FROM marcas WHERE id > 1;
DELETE FROM personas WHERE cedula NOT IN (1, 4360067);

-- ============================================================
-- 1. LOCALES, CAJA Y MESAS
-- ============================================================
UPDATE locales SET cod_num = '001', latitud = -25.7500, longitud = -56.4333, actualizado_por = 1 WHERE id = 1;

INSERT INTO locales (id, nombre, cod_num, latitud, longitud, actualizado_por) VALUES
(2, 'Sucursal Norte', '002', -25.7500, -56.4333, 1);

DELETE FROM mesas WHERE id_localfk = 2 AND nombre = 'Delivery/Retiro';

INSERT INTO cajas (id, fecha_creado, monto_apertura, monto_cierre, id_usuariofk, actualizado_por) VALUES
(1, CURRENT_TIMESTAMP, 500000.00, NULL, 1, 1),
(2, CURRENT_TIMESTAMP, 350000.00, NULL, 1, 1),
(3, CURRENT_TIMESTAMP, 250000.00, NULL, 1, 1);

INSERT INTO vendedores (id, salario, comision, cod_num, estado, id_usuariofk, actualizado_por) VALUES
(1, 2500000.00, 5.0, 'V001', 1, 1, 1),
(2, 2300000.00, 5.0, 'V002', 1, 1, 1);

-- El trigger crea la mesa de Delivery al insertar el local; se elimina para conservar IDs deterministas en estos datos.
INSERT INTO mesas (id, nombre, estado, capacidad, id_localfk, actualizado_por) VALUES
(1, 'Mesa 1', 1, 4, 1, 1), (2, 'Mesa 2', 1, 2, 1, 1), (3, 'Mesa 3', 1, 6, 1, 1), (4, 'Mesa 4', 1, 4, 1, 1);

-- ============================================================
-- 2. PERSONAS, CLIENTES Y PROVEEDORES
-- ============================================================
INSERT INTO personas (cedula, nombres, apellidos, telefono, direccion, nacionalidad, actualizado_por) VALUES
(2000002, 'Maria', 'Gomez', NULL, 'Barrio Centro', 'PRY', 1),
(2000003, 'Carlos', 'Lopez', '971654321', NULL, 'PRY', 1),
(2000004, 'Ana', 'Martinez', NULL, NULL, 'ARG', 1),
(3000001, 'Distribuidora', 'Sur', '982111222', 'Ruta 8 km 2', 'PRY', 1),
(3000002, 'Carnes', 'Premium', NULL, 'Mercado Central', 'PRY', 1),
(3000003, 'Bebidas', 'S.A.', '973333444', NULL, 'PRY', 1),
(3000004, 'Empaques', 'Global', NULL, NULL, 'PRY', 1);

INSERT INTO clientes (id, id_personafk, ruc, razon_social, persona_fisica, actualizado_por) VALUES
(2, 2000002, 0, NULL, 1, 1),
(3, 2000003, NULL, 'Carlos Lopez', 1, 1),
(4, 2000004, 7, 'Ana Martinez', 1, 1);

INSERT INTO proveedores (id, id_personafk, razon_social, ruc, correo, estado, actualizado_por) VALUES
(1, 3000001, 'Distribuidora Sur S.A.', 5, 'ventas@dsur.com.py', 1, 1),
(2, 3000002, 'Carnes Premium', 8, NULL, 1, 1),
(3, 3000003, 'Bebidas S.A.', 1, 'contacto@bebidas.com', 1, 1),
(4, 3000004, 'Empaques Global', 4, NULL, 1, 1);

-- ============================================================
-- 3. PRODUCTOS -> VARIANTES (HEX PK) -> PRECIOS
-- ============================================================
-- ==========================================
-- 1. CATEGORIAS
-- ==========================================
INSERT INTO categorias (id, nombre, descripcion, estado) VALUES
(1, 'Hamburguesas', 'Hamburguesas clásicas y especiales de línea simple', 1),
(2, 'Línea Doble Carne', 'Hamburguesas de doble carne y porciones reforzadas', 1),
(3, 'Agregados', 'Adicionales y extras para hamburguesas y sándwiches', 1),
(4, 'Papas fritas', 'Porciones de papas fritas en distintos tamaños', 1),
(5, 'Bebidas', 'Gaseosas y bebidas en distintas presentaciones', 1),
(6, 'Árabe', 'Sándwiches árabes de pollo, mixto o carne', 1),
(7, 'Sándwich de Carne', 'Sándwiches preparados con carne', 1),
(8, 'Sándwich de Pollo', 'Sándwiches preparados con filete de pollo', 1);

-- ==========================================
-- 2. PRODUCTOS
-- ==========================================
-- Categoría 1: Hamburguesas
INSERT INTO productos (id, nombre, descripcion, estado, impuesto, pesable, perecedero, costeo, unidad_medida, es_ingrediente, es_comida, id_categoriafk, id_marcafk) VALUES
(1, 'Basic', 'Pan Brioche, carne, cheddar', 1, 10, 0, 1, NULL, 'UND', 0, 1, 1, 1),
(2, 'Onion', 'Pan Brioche, carne, cheddar, cebolla morada, cebolla caramelizada, pepinillos.', 1, 10, 0, 1, NULL, 'UND', 0, 1, 1, 1),
(3, 'Classic', 'Pan Brioche, carne, cheddar, huevo, lechuga, tomate', 1, 10, 0, 1, NULL, 'UND', 0, 1, 1, 1),
(4, 'Bacon', 'Pan Brioche, carne, cheddar, doble panceta, cebolla morada.', 1, 10, 0, 1, NULL, 'UND', 0, 1, 1, 1),
(5, 'Cheese', 'Pan Brioche, carne, cheddar, mozzarella, katupiry.', 1, 10, 0, 1, NULL, 'UND', 0, 1, 1, 1),
(6, 'American', 'Pan Brioche, carne, cheddar, panceta, huevo, Salsa Barbacoa.', 1, 10, 0, 1, NULL, 'UND', 0, 1, 1, 1),
(7, 'Big de la casa', 'Pan Brioche, carne, cheddar, panceta, pepinillo, tomate, cebolla morada y lechuga.', 1, 10, 0, 1, NULL, 'UND', 0, 1, 1, 1),
(8, 'Texas', 'Pan Brioche, carne, cheddar, huevo, panceta, repollo, salsa picante.', 1, 10, 0, 1, NULL, 'UND', 0, 1, 1, 1);

-- Categoría 2: Línea Doble Carne
INSERT INTO productos (id, nombre, descripcion, estado, impuesto, pesable, perecedero, costeo, unidad_medida, es_ingrediente, es_comida, id_categoriafk, id_marcafk) VALUES
(9, 'Extreme', 'Pan Brioche, doble carne, doble cheddar, repollo morado.', 1, 10, 0, 1, NULL, 'UND', 0, 1, 2, 1),
(10, 'Keto', 'Doble carne, doble cheddar, panceta, cebolla morada, tomate (envuelto en Repollo)', 1, 10, 0, 1, NULL, 'UND', 0, 1, 2, 1),
(11, 'Big Doble', 'Pan brioche, doble carne, doble cheddar, doble panceta, cebolla morada y pepinillos.', 1, 10, 0, 1, NULL, 'UND', 0, 1, 2, 1),
(12, 'Big King', 'Pan brioche, doble carne, doble cheddar, doble panceta, repollo morado y pepinillos', 1, 10, 0, 1, NULL, 'UND', 0, 1, 2, 1),
(13, 'Big Long', 'Pan Baguette, doble carne, doble mozzarella, cebolla caramelizada, panceta crujiente, tomate y lechuga repollada.', 1, 10, 0, 1, NULL, 'UND', 0, 1, 2, 1),
(14, 'Cheese Bacon', 'Pan Brioche, doble carne, doble cheddar, mozzarella, katupiry y doble panceta crujiente.', 1, 10, 0, 1, NULL, 'UND', 0, 1, 2, 1);

-- Categoría 3: Agregados
INSERT INTO productos (id, nombre, descripcion, estado, impuesto, pesable, perecedero, costeo, unidad_medida, es_ingrediente, es_comida, id_categoriafk, id_marcafk) VALUES
(15, 'Huevo', 'Agregado de huevo', 1, 10, 0, 1, NULL, 'UND', 1, 1, 3, 1),
(16, 'Cheddar', 'Agregado de queso cheddar', 1, 10, 0, 1, NULL, 'UND', 1, 1, 3, 1),
(17, 'Mozzarella', 'Agregado de queso mozzarella', 1, 10, 0, 1, NULL, 'UND', 1, 1, 3, 1),
(18, 'Katupiry', 'Agregado de katupiry', 1, 10, 0, 1, NULL, 'UND', 1, 1, 3, 1),
(19, 'Panceta', 'Agregado de panceta', 1, 10, 0, 1, NULL, 'UND', 1, 1, 3, 1),
(20, 'Carne', 'Agregado de carne', 1, 10, 0, 1, NULL, 'UND', 1, 1, 3, 1),
(21, 'Carne y Cheddar', 'Agregado combinado de carne y cheddar', 1, 10, 0, 1, NULL, 'UND', 1, 1, 3, 1);

-- Categoría 4: Papas fritas
INSERT INTO productos (id, nombre, descripcion, estado, impuesto, pesable, perecedero, costeo, unidad_medida, es_ingrediente, es_comida, id_categoriafk, id_marcafk) VALUES
(22, 'Papas fritas', 'Porción de papas fritas', 1, 10, 0, 1, NULL, 'UND', 0, 1, 4, 1);

-- Categoría 5: Bebidas
INSERT INTO productos (id, nombre, descripcion, estado, impuesto, pesable, perecedero, costeo, unidad_medida, es_ingrediente, es_comida, id_categoriafk, id_marcafk) VALUES
(23, 'Coca', 'Gaseosa Coca-Cola', 1, 10, 0, 1, NULL, 'UND', 0, 0, 5, 1);

-- Categoría 6: Árabe
INSERT INTO productos (id, nombre, descripcion, estado, impuesto, pesable, perecedero, costeo, unidad_medida, es_ingrediente, es_comida, id_categoriafk, id_marcafk) VALUES
(24, 'Árabe', 'Sándwich árabe', 1, 10, 0, 1, NULL, 'UND', 0, 1, 6, 1);

-- Categoría 7: Sándwich de Carne
INSERT INTO productos (id, nombre, descripcion, estado, impuesto, pesable, perecedero, costeo, unidad_medida, es_ingrediente, es_comida, id_categoriafk, id_marcafk) VALUES
(25, 'Sándwich de Carne', 'Variedades de sándwich de carne', 1, 10, 0, 1, NULL, 'UND', 0, 1, 7, 1);

-- Categoría 8: Sándwich de Pollo
INSERT INTO productos (id, nombre, descripcion, estado, impuesto, pesable, perecedero, costeo, unidad_medida, es_ingrediente, es_comida, id_categoriafk, id_marcafk) VALUES
(26, 'Sándwich de Pollo', 'Variedades de sándwich de pollo', 1, 10, 0, 1, NULL, 'UND', 0, 1, 8, 1);

-- ==========================================
-- 3. DETALLES_PRODUCTO
-- ==========================================
-- Hamburguesas (000001 - 000008)
INSERT INTO detalles_producto (cod_barra, unidad_por_lote, color, tamanho, id_productofk) VALUES
('000001', 1, NULL, 1, 1),
('000002', 1, NULL, 1, 2),
('000003', 1, NULL, 1, 3),
('000004', 1, NULL, 1, 4),
('000005', 1, NULL, 1, 5),
('000006', 1, NULL, 1, 6),
('000007', 1, NULL, 1, 7),
('000008', 1, NULL, 1, 8);

-- Línea Doble Carne (000009 - 000014)
INSERT INTO detalles_producto (cod_barra, unidad_por_lote, color, tamanho, id_productofk) VALUES
('000009', 1, NULL, 2, 9),
('000010', 1, NULL, 2, 10),
('000011', 1, NULL, 2, 11),
('000012', 1, NULL, 2, 12),
('000013', 1, NULL, 2, 13),
('000014', 1, NULL, 2, 14);

-- Agregados (000015 - 000021)
INSERT INTO detalles_producto (cod_barra, unidad_por_lote, color, tamanho, id_productofk) VALUES
('000015', 1, NULL, NULL, 15),
('000016', 1, NULL, NULL, 16),
('000017', 1, NULL, NULL, 17),
('000018', 1, NULL, NULL, 18),
('000019', 1, NULL, NULL, 19),
('000020', 1, NULL, NULL, 20),
('000021', 1, NULL, NULL, 21);

-- Papas fritas (000022 - 000023)
INSERT INTO detalles_producto (cod_barra, unidad_por_lote, color, tamanho, id_productofk) VALUES
('000022', 1, 'Pequeñas', 1, 22),
('000023', 1, 'Grandes', 2, 22);

-- Bebidas (000024 - 000026)
INSERT INTO detalles_producto (cod_barra, unidad_por_lote, color, tamanho, id_productofk) VALUES
('000024', 1, '250 ml', 250, 23),
('000025', 1, '500 ml', 500, 23),
('000026', 1, '1 litro', 1000, 23);

-- Árabe (000027 - 000029)
INSERT INTO detalles_producto (cod_barra, unidad_por_lote, color, tamanho, id_productofk) VALUES
('000027', 1, 'Pollo', 1, 24),
('000028', 1, 'Mixto', 1, 24),
('000029', 1, 'Carne', 1, 24);

-- Sándwich de Carne (000030 - 000031)
INSERT INTO detalles_producto (cod_barra, unidad_por_lote, color, tamanho, id_productofk) VALUES
('000030', 1, 'Sandwich normal: Carne, mozzarellla, jamón, huevo, tomate y lechuga', 1, 25),
('000031', 1, 'Sandwich de la casa: Carne, cheddar, mozzarella, panceta, cebolla caramelizada, huevo, tomate y lechuga', 1, 25);

-- Sándwich de Pollo (000032 - 000033)
INSERT INTO detalles_producto (cod_barra, unidad_por_lote, color, tamanho, id_productofk) VALUES
('000032', 1, 'Pollo clasico: filete de pechuga, mozzarella, tomate y lechuga', 1, 26),
('000033', 1, 'Pollo Cheese: filete de pollo, mozzarella, katupiry, cebolla caramelizada, tomate y lechuga', 1, 26);

-- ==========================================
-- 4. PRECIOS
-- ==========================================
INSERT INTO precios (id, monto, valido_desde) VALUES
(1, 14000.0, '2026-12-01'),
(2, 18000.0, '2026-12-01'),
(3, 18000.0, '2026-12-01'),
(4, 20000.0, '2026-12-01'),
(5, 20000.0, '2026-12-01'),
(6, 20000.0, '2026-12-01'),
(7, 22000.0, '2026-12-01'),
(8, 22000.0, '2026-12-01'),
(9, 23000.0, '2026-12-01'),
(10, 25000.0, '2026-12-01'),
(11, 27000.0, '2026-12-01'),
(12, 28000.0, '2026-12-01'),
(13, 30000.0, '2026-12-01'),
(14, 33000.0, '2026-12-01'),
(15, 2000.0, '2026-12-01'),
(16, 3000.0, '2026-12-01'),
(17, 3000.0, '2026-12-01'),
(18, 3000.0, '2026-12-01'),
(19, 3000.0, '2026-12-01'),
(20, 7000.0, '2026-12-01'),
(21, 10000.0, '2026-12-01'),
(22, 8000.0, '2026-12-01'),
(23, 13000.0, '2026-12-01'),
(24, 5000.0, '2026-12-01'),
(25, 8000.0, '2026-12-01'),
(26, 10000.0, '2026-12-01'),
(27, 17000.0, '2026-12-01'),
(28, 22000.0, '2026-12-01'),
(29, 25000.0, '2026-12-01'),
(30, 20000.0, '2026-12-01'),
(31, 26000.0, '2026-12-01'),
(32, 17000.0, '2026-12-01'),
(33, 25000.0, '2026-12-01');

-- ==========================================
-- 5. DETALLES_PRECIO
-- ==========================================
INSERT INTO detalles_precio (id_preciofk, id_detalleproductofk) VALUES
(1, '000001'),
(2, '000002'),
(3, '000003'),
(4, '000004'),
(5, '000005'),
(6, '000006'),
(7, '000007'),
(8, '000008'),
(9, '000009'),
(10, '000010'),
(11, '000011'),
(12, '000012'),
(13, '000013'),
(14, '000014'),
(15, '000015'),
(16, '000016'),
(17, '000017'),
(18, '000018'),
(19, '000019'),
(20, '000020'),
(21, '000021'),
(22, '000022'),
(23, '000023'),
(24, '000024'),
(25, '000025'),
(26, '000026'),
(27, '000027'),
(28, '000028'),
(29, '000029'),
(30, '000030'),
(31, '000031'),
(32, '000032'),
(33, '000033');

-- Stock para las 33 variantes; el id de stock coincide con el codigo de detalle.
INSERT INTO stocks (id, cant_deposito, cant_mostrador, cant_reservado, id_detalleproductofk, id_localfk, actualizado_por) VALUES
(1, 50, 20, 0, '000001', 1, 1),
(2, 50, 20, 0, '000002', 1, 1),
(3, 50, 20, 0, '000003', 1, 1),
(4, 50, 20, 0, '000004', 1, 1),
(5, 50, 20, 0, '000005', 1, 1),
(6, 50, 20, 0, '000006', 1, 1),
(7, 50, 20, 0, '000007', 1, 1),
(8, 50, 20, 0, '000008', 1, 1),
(9, 50, 20, 0, '000009', 1, 1),
(10, 50, 20, 0, '000010', 1, 1),
(11, 50, 20, 0, '000011', 1, 1),
(12, 50, 20, 0, '000012', 1, 1),
(13, 50, 20, 0, '000013', 1, 1),
(14, 50, 20, 0, '000014', 1, 1),
(15, 50, 20, 0, '000015', 1, 1),
(16, 50, 20, 0, '000016', 1, 1),
(17, 50, 20, 0, '000017', 1, 1),
(18, 50, 20, 0, '000018', 1, 1),
(19, 50, 20, 0, '000019', 1, 1),
(20, 50, 20, 0, '000020', 1, 1),
(21, 50, 20, 0, '000021', 1, 1),
(22, 50, 20, 0, '000022', 1, 1),
(23, 50, 20, 0, '000023', 1, 1),
(24, 50, 20, 0, '000024', 1, 1),
(25, 50, 20, 0, '000025', 1, 1),
(26, 50, 20, 0, '000026', 1, 1),
(27, 50, 20, 0, '000027', 1, 1),
(28, 50, 20, 0, '000028', 1, 1),
(29, 50, 20, 0, '000029', 1, 1),
(30, 50, 20, 0, '000030', 1, 1),
(31, 50, 20, 0, '000031', 1, 1),
(32, 50, 20, 0, '000032', 1, 1),
(33, 50, 20, 0, '000033', 1, 1);

-- ============================================================
-- 4. COMPRAS (24 casos)
-- ============================================================
INSERT INTO compras (id, nro, id_localfk, fecha, estado, monto_entrega, total_cuotas, tipo_credito, id_proveedorfk, id_cajafk, actualizado_por) VALUES
-- 4x Contado
(1, '001-001-001', 1, CURRENT_TIMESTAMP, 1, 150000.0, 0, 0, 1, 1, 1),
(2, '001-001-002', 1, CURRENT_TIMESTAMP, 1, 70000.0,  0, 0, 2, 1, 1),
(3, '001-001-003', 1, CURRENT_TIMESTAMP, 1, 50000.0,  0, 0, 3, 1, 1),
(4, '001-001-004', 1, CURRENT_TIMESTAMP, 1, 60000.0,  0, 0, 4, 1, 1),
-- 4x Crédito Impago
(5, '001-001-005', 1, CURRENT_TIMESTAMP, 1, 0, 2, 1, 1, 1, 1),
(6, '001-001-006', 1, CURRENT_TIMESTAMP, 1, 0, 1, 1, 2, 1, 1),
(7, '001-001-007', 1, CURRENT_TIMESTAMP, 1, 0, 2, 1, 3, 1, 1),
(8, '001-001-008', 1, CURRENT_TIMESTAMP, 1, 0, 2, 1, 4, 1, 1),
-- 4x Crédito Parcial
(9, '001-001-009', 1, CURRENT_TIMESTAMP, 1, 50000.0, 2, 1, 1, 1, 1),
(10,'001-001-010', 1, CURRENT_TIMESTAMP, 1, 0,       2, 1, 2, 1, 1),
(11,'001-001-011', 1, CURRENT_TIMESTAMP, 1, 20000.0, 1, 1, 3, 1, 1),
(12,'001-001-012', 1, CURRENT_TIMESTAMP, 1, 10000.0, 2, 1, 4, 1, 1),
-- 4x Crédito Totalmente Pagado
(13,'001-001-013', 1, CURRENT_TIMESTAMP, 1, 0, 1, 1, 1, 1, 1),
(14,'001-001-014', 1, CURRENT_TIMESTAMP, 1, 0, 2, 1, 2, 1, 1),
(15,'001-001-015', 1, CURRENT_TIMESTAMP, 1, 20000.0, 1, 1, 3, 1, 1),
(16,'001-001-016', 1, CURRENT_TIMESTAMP, 1, 0, 2, 1, 4, 1, 1),
-- Compras adicionales: contado, credito pendiente, parcial y pagado.
(17,'001-001-017', 1, CURRENT_TIMESTAMP, 1, 150000.0, 0, 0, 1, 1, 1),
(18,'001-001-018', 1, CURRENT_TIMESTAMP, 1, 120000.0, 0, 0, 2, 1, 1),
(19,'001-001-019', 1, CURRENT_TIMESTAMP, 1, 0, 2, 1, 3, 1, 1),
(20,'001-001-020', 1, CURRENT_TIMESTAMP, 1, 0, 1, 1, 4, 1, 1),
(21,'001-001-021', 1, CURRENT_TIMESTAMP, 1, 40000.0, 2, 1, 1, 1, 1),
(22,'001-001-022', 1, CURRENT_TIMESTAMP, 1, 20000.0, 1, 1, 2, 1, 1),
(23,'001-001-023', 1, CURRENT_TIMESTAMP, 1, 0, 1, 1, 3, 1, 1),
(24,'001-001-024', 1, CURRENT_TIMESTAMP, 1, 50000.0, 2, 1, 4, 1, 1);

-- id_stockfk apunta a stocks; los IDs del 1 al 33 corresponden a los detalles 000001-000033.
INSERT INTO detalle_compra (cantidad, precio, id_comprafk, id_stockfk, actualizado_por) VALUES
(10, 5000.0, 1, 1, 1), (10, 10000.0, 1, 2, 1), (10, 3500.0, 2, 3, 1), (10, 3500.0, 2, 4, 1),
(5, 10000.0, 3, 5, 1), (10, 6000.0, 4, 6, 1), (20, 5000.0, 5, 7, 1), (10, 10000.0, 6, 8, 1),
(20, 3500.0, 7, 9, 1), (10, 10000.0, 8, 10, 1), (10, 10000.0, 9, 11, 1), (10, 5000.0, 9, 12, 1),
(20, 6000.0, 10, 13, 1), (10, 10000.0, 11, 14, 1), (20, 3500.0, 12, 15, 1), (10, 5000.0, 13, 16, 1),
(10, 10000.0, 14, 17, 1), (20, 6000.0, 15, 18, 1), (10, 10000.0, 16, 19, 1),
(5, 18000.0, 17, 13, 1), (10, 6000.0, 17, 20, 1),
(20, 6000.0, 18, 26, 1),
(5, 20000.0, 19, 14, 1),
(10, 13000.0, 20, 28, 1),
(20, 8000.0, 21, 23, 1),
(10, 12000.0, 22, 30, 1),
(20, 1500.0, 23, 19, 1),
(10, 15000.0, 24, 31, 1);

INSERT INTO cuotas_compra (estado, monto, fecha, id_comprafk, actualizado_por) VALUES
(1, 50000.0, '2026-11-01', 5, 1), (1, 50000.0, '2026-12-01', 5, 1), (1, 100000.0, '2026-11-01', 6, 1),
(1, 35000.0, '2026-10-01', 7, 1), (1, 35000.0, '2026-11-01', 7, 1), (1, 50000.0, '2026-11-01', 8, 1), (1, 50000.0, '2026-12-01', 8, 1),
(2, 50000.0, '2026-09-01', 9, 1), (1, 50000.0, '2026-10-01', 9, 1), (2, 60000.0, '2026-09-01', 10, 1), (1, 60000.0, '2026-10-01', 10, 1),
(1, 80000.0, '2026-11-01', 11, 1), (2, 30000.0, '2026-09-01', 12, 1), (1, 30000.0, '2026-10-01', 12, 1),
(2, 50000.0, '2026-08-01', 13, 1), (2, 50000.0, '2026-08-01', 14, 1), (2, 50000.0, '2026-09-01', 14, 1),
(2, 100000.0, '2026-09-01', 15, 1), (2, 50000.0, '2026-08-01', 16, 1), (2, 50000.0, '2026-09-01', 16, 1),
(1, 50000.0, '2026-12-15', 19, 1), (1, 50000.0, '2027-01-15', 19, 1),
(1, 130000.0, '2026-12-15', 20, 1),
(2, 60000.0, '2026-12-15', 21, 1), (1, 60000.0, '2027-01-15', 21, 1),
(1, 100000.0, '2026-12-15', 22, 1),
(2, 30000.0, '2026-12-15', 23, 1),
(2, 50000.0, '2026-12-15', 24, 1), (2, 50000.0, '2027-01-15', 24, 1);

INSERT INTO pagos_compra (monto, fecha, tipo, id_comprafk, id_cajafk, actualizado_por) VALUES
(150000.0, CURRENT_TIMESTAMP, 1, 1, 1, 1), (70000.0, CURRENT_TIMESTAMP, 1, 2, 1, 1),
(50000.0, CURRENT_TIMESTAMP, 1, 3, 1, 1),  (60000.0, CURRENT_TIMESTAMP, 1, 4, 1, 1),
(50000.0, CURRENT_TIMESTAMP, 1, 9, 1, 1),  (20000.0, CURRENT_TIMESTAMP, 1, 11, 1, 1), (10000.0, CURRENT_TIMESTAMP, 1, 12, 1, 1),
(20000.0, CURRENT_TIMESTAMP, 1, 15, 1, 1),
(50000.0, CURRENT_TIMESTAMP, 2, 9, 1, 1),  (60000.0, CURRENT_TIMESTAMP, 2, 10, 1, 1), (30000.0, CURRENT_TIMESTAMP, 2, 12, 1, 1),
(50000.0, CURRENT_TIMESTAMP, 2, 13, 1, 1), (50000.0, CURRENT_TIMESTAMP, 2, 14, 1, 1), (50000.0, CURRENT_TIMESTAMP, 2, 14, 1, 1),
(100000.0, CURRENT_TIMESTAMP, 2, 15, 1, 1),(50000.0, CURRENT_TIMESTAMP, 2, 16, 1, 1), (50000.0, CURRENT_TIMESTAMP, 2, 16, 1, 1),
(150000.0, CURRENT_TIMESTAMP, 1, 17, 1, 1), (120000.0, CURRENT_TIMESTAMP, 1, 18, 1, 1),
(40000.0, CURRENT_TIMESTAMP, 1, 21, 1, 1), (60000.0, CURRENT_TIMESTAMP, 2, 21, 1, 1),
(20000.0, CURRENT_TIMESTAMP, 1, 22, 1, 1),
(30000.0, CURRENT_TIMESTAMP, 2, 23, 1, 1),
(50000.0, CURRENT_TIMESTAMP, 1, 24, 1, 1), (50000.0, CURRENT_TIMESTAMP, 2, 24, 1, 1), (50000.0, CURRENT_TIMESTAMP, 2, 24, 1, 1);

-- ============================================================
-- 5. VENTAS (24 casos)
-- ============================================================
INSERT INTO timbrados (id, nro_timbrado, fin_vigencia, actualizado_por) VALUES (1, '12345678', '2027-12-31', 1);
INSERT INTO secuencias_venta (id, id_localfk, id_vendedorfk, id_timbradofk, ultimo_nro, actualizado_por) VALUES
(1, 1, 1, 1, 16, 1),
(2, 2, 2, 1, 24, 1);

INSERT INTO ventas (
    id, fecha, total_cuotas, monto_entrega, tipo_credito, estado, cod_num,
    clima, temperatura, humedad, velocidad_viento, lluvia, precipitaciones,
    evento_festivo, cantidad_personas, ocupacion,
    id_clientefk, id_localfk, id_cajafk,
    id_secuencias_ventafk, actualizado_por
) VALUES
-- 4x Contado
(1,  CURRENT_TIMESTAMP, 0, 30000.0, 0, 1, '001-001-001', 0, 28, 55, 12.5, 0.0, 0.0, 0, 2, '00:35:00', 1, 1, 1, 1, 1),
(2,  CURRENT_TIMESTAMP, 0, 54000.0, 0, 1, '001-001-002', 1, 30, 48, 10.0, 0.0, 0.0, 0, 4, '01:10:00', 2, 1, 1, 1, 1),
(3,  CURRENT_TIMESTAMP, 0, 19000.0, 0, 1, '001-001-003', 2, 27, 62, 8.5, 0.0, 0.0, 0, 3, '00:50:00', 3, 1, 1, 1, 1),
(4,  CURRENT_TIMESTAMP, 0, 60000.0, 0, 1, '001-001-004', 3, 25, 68, 14.0, 0.2, 0.2, 0, 6, '01:25:00', 4, 1, 1, 1, 1),
-- 4x Crédito Impago
(5,  CURRENT_TIMESTAMP, 2, 0, 1, 1, '001-001-005', 61, 23, 82, 16.0, 4.5, 5.0, 0, 2, '00:40:00', 1, 1, 1, 1, 1),
(6,  CURRENT_TIMESTAMP, 1, 0, 1, 1, '001-001-006', 63, 21, 88, 18.5, 8.0, 9.5, 0, 5, '01:05:00', 2, 1, 1, 1, 1),
(7,  CURRENT_TIMESTAMP, 1, 0, 1, 1, '001-001-007', 2, 26, 65, 9.0, 0.0, 0.0, 0, 3, '00:55:00', 3, 1, 1, 1, 1),
(8,  CURRENT_TIMESTAMP, 2, 0, 1, 1, '001-001-008', 95, 24, 75, 22.0, 2.0, 7.0, 1, 4, '01:30:00', 4, 1, 1, 1, 1),
-- 4x Crédito Parcial
(9,  CURRENT_TIMESTAMP, 2, 20000.0, 1, 1, '001-001-009', 0, 29, 52, 11.0, 0.0, 0.0, 0, 2, '00:45:00', 1, 1, 2, 1, 1),
(10, CURRENT_TIMESTAMP, 2, 0,       1, 1, '001-001-010', 1, 31, 46, 13.0, 0.0, 0.0, 0, 1, '00:30:00', 2, 1, 2, 1, 1),
(11, CURRENT_TIMESTAMP, 1, 14000.0, 1, 1, '001-001-011', 3, 22, 72, 15.0, 0.5, 0.8, 0, 4, '01:15:00', 3, 1, 2, 1, 1),
(12, CURRENT_TIMESTAMP, 2, 10000.0, 1, 1, '001-001-012', 61, 20, 84, 17.0, 6.0, 6.5, 0, 3, '01:00:00', 4, 1, 2, 1, 1),
-- 4x Crédito Totalmente Pagado
(13, CURRENT_TIMESTAMP, 2, 0,       1, 1, '001-001-013', 2, 27, 60, 7.0, 0.0, 0.0, 1, 6, '01:40:00', 1, 1, 2, 1, 1),
(14, CURRENT_TIMESTAMP, 1, 0,       1, 1, '001-001-014', 0, 32, 43, 12.0, 0.0, 0.0, 0, 5, '01:20:00', 2, 1, 2, 1, 1),
(15, CURRENT_TIMESTAMP, 1, 10000.0, 1, 1, '001-001-015', 1, 29, 51, 10.0, 0.0, 0.0, 0, 3, '00:50:00', 3, 1, 2, 1, 1),
(16, CURRENT_TIMESTAMP, 2, 0,       1, 1, '001-001-016', 3, 24, 70, 14.0, 0.3, 0.4, 0, 7, '01:35:00', 4, 1, 2, 1, 1),
-- Ventas adicionales: contado, credito pendiente, parcial y pagado.
(17, CURRENT_TIMESTAMP, 0, 37000.0, 0, 1, '001-001-017', 0, 30, 50, 9.5, 0.0, 0.0, 0, 2, '00:40:00', 1, 2, 3, 2, 1),
(18, CURRENT_TIMESTAMP, 0, 30000.0, 0, 1, '001-001-018', 1, 28, 57, 11.0, 0.0, 0.0, 0, 4, '01:10:00', 2, 2, 3, 2, 1),
(19, CURRENT_TIMESTAMP, 2, 0,       1, 1, '001-001-019', 61, 22, 86, 19.0, 5.5, 6.0, 0, 3, '00:55:00', 3, 2, 3, 2, 1),
(20, CURRENT_TIMESTAMP, 1, 0,       1, 1, '001-001-020', 63, 19, 90, 20.5, 10.0, 12.0, 1, 8, '01:50:00', 4, 2, 3, 2, 1),
(21, CURRENT_TIMESTAMP, 2, 10000.0, 1, 1, '001-001-021', 2, 26, 64, 8.0, 0.0, 0.0, 0, 5, '01:25:00', 1, 2, 3, 2, 1),
(22, CURRENT_TIMESTAMP, 1, 5000.0,  1, 1, '001-001-022', 3, 23, 73, 13.5, 0.4, 0.6, 0, 2, '00:35:00', 2, 2, 3, 2, 1),
(23, CURRENT_TIMESTAMP, 1, 3000.0,  1, 1, '001-001-023', 95, 21, 80, 24.0, 3.0, 8.0, 0, 6, '01:45:00', 3, 2, 3, 2, 1),
(24, CURRENT_TIMESTAMP, 2, 6000.0,  1, 1, '001-001-024', 0, 33, 40, 15.0, 0.0, 0.0, 1, 9, '02:00:00', 4, 2, 3, 2, 1);

-- Precios de venta guardados como fotografia historica en cada detalle.
INSERT INTO detalle_venta (cantidad, precio, id_detalleproductofk, id_ventafk, actualizado_por) VALUES
(1, 20000.0, '000004', 1, 1), (1, 10000.0, '000026', 1, 1),
(2, 20000.0, '000022', 2, 1), (2, 7000.0,  '000024', 2, 1),
(1, 12000.0, '000001', 3, 1), (1, 7000.0,  '000025', 3, 1),
(3, 20000.0, '000005', 4, 1),
(2, 20000.0, '000006', 5, 1), (4, 10000.0, '000026', 6, 1),
(1, 12000.0, '000002', 7, 1), (1, 7000.0,  '000024', 7, 1),
(2, 20000.0, '000023', 8, 1), (2, 20000.0, '000007', 9, 1),
(2, 10000.0, '000026', 9, 1), (3, 20000.0, '000022', 10, 1),
(4, 7000.0,  '000024', 11, 1), (5, 12000.0, '000003', 12, 1),
(2, 20000.0, '000008', 13, 1), (1, 20000.0, '000023', 14, 1),
(3, 10000.0, '000026', 15, 1), (2, 12000.0, '000001', 16, 1),
(1, 30000.0, '000013', 17, 1), (1, 7000.0, '000020', 17, 1),
(1, 22000.0, '000008', 18, 1), (1, 8000.0, '000025', 18, 1),
(1, 33000.0, '000014', 19, 1),
(1, 25000.0, '000029', 20, 1),
(1, 20000.0, '000030', 21, 1), (1, 2000.0, '000015', 21, 1),
(1, 17000.0, '000032', 22, 1),
(1, 20000.0, '000005', 23, 1), (1, 3000.0, '000016', 23, 1),
(1, 26000.0, '000031', 24, 1), (1, 10000.0, '000021', 24, 1);

INSERT INTO cuotas_venta (estado, monto, fecha, id_ventafk, actualizado_por) VALUES
(1, 20000.0, '2026-10-01', 5, 1), (1, 20000.0, '2026-11-01', 5, 1), (1, 40000.0, '2026-10-01', 6, 1),
(1, 19000.0, '2026-10-01', 7, 1), (1, 20000.0, '2026-10-01', 8, 1), (1, 20000.0, '2026-11-01', 8, 1),
(2, 20000.0, '2026-09-01', 9, 1), (1, 20000.0, '2026-10-01', 9, 1), (2, 30000.0, '2026-09-01', 10, 1), (1, 30000.0, '2026-10-01', 10, 1),
(1, 14000.0, '2026-10-01', 11, 1), (2, 25000.0, '2026-09-01', 12, 1), (1, 25000.0, '2026-10-01', 12, 1),
(2, 20000.0, '2026-08-01', 13, 1), (2, 20000.0, '2026-09-01', 13, 1), (2, 20000.0, '2026-08-01', 14, 1),
(2, 20000.0, '2026-09-01', 15, 1), (2, 12000.0, '2026-08-01', 16, 1), (2, 12000.0, '2026-09-01', 16, 1),
(1, 16500.0, '2026-12-15', 19, 1), (1, 16500.0, '2027-01-15', 19, 1),
(1, 25000.0, '2026-12-15', 20, 1),
(2, 6000.0, '2026-12-15', 21, 1), (1, 6000.0, '2027-01-15', 21, 1),
(1, 12000.0, '2026-12-15', 22, 1),
(2, 20000.0, '2026-12-15', 23, 1),
(2, 15000.0, '2026-12-15', 24, 1), (2, 15000.0, '2027-01-15', 24, 1);

INSERT INTO pagos_venta (monto, fecha, tipo, id_ventafk, id_cajafk, actualizado_por) VALUES
(30000.0, CURRENT_TIMESTAMP, 1, 1, 1, 1), (54000.0, CURRENT_TIMESTAMP, 1, 2, 1, 1),
(19000.0, CURRENT_TIMESTAMP, 1, 3, 1, 1), (60000.0, CURRENT_TIMESTAMP, 1, 4, 1, 1),
(20000.0, CURRENT_TIMESTAMP, 1, 9, 1, 1), (14000.0, CURRENT_TIMESTAMP, 1, 11, 1, 1), (10000.0, CURRENT_TIMESTAMP, 1, 12, 1, 1),
(10000.0, CURRENT_TIMESTAMP, 1, 15, 1, 1),
(20000.0, CURRENT_TIMESTAMP, 2, 9, 1, 1), (30000.0, CURRENT_TIMESTAMP, 2, 10, 1, 1), (25000.0, CURRENT_TIMESTAMP, 2, 12, 1, 1),
(20000.0, CURRENT_TIMESTAMP, 2, 13, 1, 1), (20000.0, CURRENT_TIMESTAMP, 2, 13, 1, 1), (20000.0, CURRENT_TIMESTAMP, 2, 14, 1, 1),
(20000.0, CURRENT_TIMESTAMP, 2, 15, 1, 1), (12000.0, CURRENT_TIMESTAMP, 2, 16, 1, 1), (12000.0, CURRENT_TIMESTAMP, 2, 16, 1, 1),
(37000.0, CURRENT_TIMESTAMP, 1, 17, 1, 1), (30000.0, CURRENT_TIMESTAMP, 1, 18, 1, 1),
(10000.0, CURRENT_TIMESTAMP, 1, 21, 1, 1), (6000.0, CURRENT_TIMESTAMP, 2, 21, 1, 1),
(5000.0, CURRENT_TIMESTAMP, 1, 22, 1, 1),
(3000.0, CURRENT_TIMESTAMP, 1, 23, 1, 1), (20000.0, CURRENT_TIMESTAMP, 2, 23, 1, 1),
(6000.0, CURRENT_TIMESTAMP, 1, 24, 1, 1), (15000.0, CURRENT_TIMESTAMP, 2, 24, 1, 1), (15000.0, CURRENT_TIMESTAMP, 2, 24, 1, 1);

-- ============================================================
-- 6. COMANDAS / ORDENES (33 variantes x estados de impresion)
-- ============================================================
INSERT INTO ordenes (estado, cantidad, observacion, id_mesafk, id_clientefk, id_detalleproductofk, id_preciofk, tipo, estado_impresion, last_print_error, actualizado_por) VALUES
-- Pendientes: detalles 000001-000009.
(1, 2, 'Sin mayonesa', 1, 1, '000001', 1, 1, 'PENDIENTE', NULL, 1),
(1, 1, 'Sin cebolla',  2, 2, '000002', 2, 1, 'PENDIENTE', NULL, 1),
(1, 1, 'Sin tomate',   3, 3, '000003', 3, 1, 'PENDIENTE', NULL, 1),
(1, 1, NULL,           4, 4, '000004', 4, 1, 'PENDIENTE', NULL, 1),
(1, 2, NULL,           1, 1, '000005', 5, 1, 'PENDIENTE', NULL, 1),
(1, 1, 'Poco hecha',   2, 2, '000006', 6, 1, 'PENDIENTE', NULL, 1),
(1, 1, NULL,           3, 3, '000007', 7, 1, 'PENDIENTE', NULL, 1),
(1, 2, 'Sin picante',  4, 4, '000008', 8, 1, 'PENDIENTE', NULL, 1),
(1, 1, NULL,           1, 1, '000009', 9, 1, 'PENDIENTE', NULL, 1),
-- En preparacion: detalles 000010-000017.
(2, 1, 'Rapido',       1, 1, '000010', 10, 2, 'IMPRESO', NULL, 1),
(2, 1, NULL,           2, 2, '000011', 11, 2, 'IMPRESO', NULL, 1),
(2, 2, NULL,           3, 3, '000012', 12, 2, 'IMPRESO', NULL, 1),
(2, 1, 'Sin lechuga',  4, 4, '000013', 13, 2, 'IMPRESO', NULL, 1),
(2, 1, NULL,           1, 1, '000014', 14, 2, 'IMPRESO', NULL, 1),
(2, 2, NULL,           2, 2, '000015', 15, 2, 'IMPRESO', NULL, 1),
(2, 1, NULL,           3, 3, '000016', 16, 2, 'IMPRESO', NULL, 1),
(2, 1, NULL,           4, 4, '000017', 17, 2, 'IMPRESO', NULL, 1),
-- Completadas: detalles 000018-000025.
(3, 1, NULL,           1, 1, '000018', 18, 1, 'IMPRESO', NULL, 1),
(3, 1, NULL,           2, 2, '000019', 19, 1, 'IMPRESO', NULL, 1),
(3, 1, NULL,           3, 3, '000020', 20, 1, 'IMPRESO', NULL, 1),
(3, 1, NULL,           4, 4, '000021', 21, 1, 'IMPRESO', NULL, 1),
(3, 1, 'Bien crocantes', 1, 1, '000022', 22, 1, 'IMPRESO', NULL, 1),
(3, 1, NULL,           2, 2, '000023', 23, 1, 'IMPRESO', NULL, 1),
(3, 1, NULL,           3, 3, '000024', 24, 1, 'IMPRESO', NULL, 1),
(3, 1, NULL,           4, 4, '000025', 25, 1, 'IMPRESO', NULL, 1),
-- Fallos de impresion: detalles 000026-000033.
(1, 1, NULL,           1, 1, '000026', 26, 3, 'FALLO', 'Network timeout', 1),
(1, 1, NULL,           2, 2, '000027', 27, 3, 'FALLO', 'Printer out of paper', 1),
(1, 1, NULL,           3, 3, '000028', 28, 3, 'FALLO', 'Connection refused', 1),
(1, 1, NULL,           4, 4, '000029', 29, 3, 'FALLO', 'Device offline', 1),
(1, 1, NULL,           1, 1, '000030', 30, 3, 'FALLO', 'Network timeout', 1),
(1, 1, NULL,           2, 2, '000031', 31, 3, 'FALLO', 'Printer out of paper', 1),
(1, 1, NULL,           3, 3, '000032', 32, 3, 'FALLO', 'Connection refused', 1),
(1, 1, NULL,           4, 4, '000033', 33, 3, 'FALLO', 'Device offline', 1);

-- ============================================================
-- 7. RESERVAS (16 Casos - Exactamente igual a iteraciones previas)
-- ============================================================
INSERT INTO reservas (estado, cantidad_personas, observacion, fecha_reserva, tiempo_estimado, tiempo_ocupacion, id_mesafk, id_clientefk, actualizado_por) VALUES
(1, 4, 'Cena de negocios', '2026-10-01 20:00:00', '02:00:00', NULL, 1, 1, 1),
(1, 6, 'Cumpleaños',       '2026-10-02 21:00:00', '03:00:00', NULL, 2, 2, 1),
(1, 2, 'Aniversario',      '2026-10-03 19:30:00', '01:30:00', NULL, 3, 3, 1),
(1, 8, 'Despedida',        '2026-10-04 22:00:00', '04:00:00', NULL, 4, 4, 1),
(2, 6, 'Traen torta',      '2026-09-25 19:30:00', '03:00:00', '01:15:00', 1, 3, 1),
(2, 2, 'Llegan tarde',     '2026-09-25 20:00:00', '01:30:00', '00:45:00', 2, 4, 1),
(2, 4, 'Reunión',          '2026-09-25 21:00:00', '02:00:00', '00:10:00', 3, 1, 1),
(2, 8, 'Familia',          '2026-09-25 13:00:00', '02:30:00', '01:50:00', 4, 2, 1),
(3, 2, NULL,               '2026-09-20 20:00:00', '01:30:00', '01:40:00', 1, 4, 1),
(3, 4, NULL,               '2026-09-19 21:00:00', '02:00:00', '02:15:00', 2, 1, 1),
(3, 6, NULL,               '2026-09-18 19:30:00', '03:00:00', '02:50:00', 3, 2, 1),
(3, 2, NULL,               '2026-09-17 22:00:00', '01:00:00', '01:05:00', 4, 3, 1),
(4, 2, 'Llamaron cancelando', '2026-09-24 20:00:00', '01:00:00', NULL, 1, 2, 1),
(4, 4, 'No show',             '2026-09-23 21:00:00', '02:00:00', NULL, 2, 3, 1),
(4, 3, 'Cancelado por lluvia','2026-09-22 19:00:00', '01:30:00', NULL, 3, 4, 1),
(4, 5, 'No show',             '2026-09-21 21:30:00', '02:00:00', NULL, 4, 1, 1);

PRAGMA foreign_keys = ON;
-- ============================================================
-- ESTRUCTURA DE BASE DE DATOS (Adaptada para Turso / libSQL)
-- ============================================================

DROP TABLE IF EXISTS cuotas_compra;
DROP TABLE IF EXISTS pagos_compra;
DROP TABLE IF EXISTS reservas;
DROP TABLE IF EXISTS ordenes;
DROP TABLE IF EXISTS egresos;
DROP TABLE IF EXISTS detalle_compra;
DROP TABLE IF EXISTS compras;
DROP TABLE IF EXISTS pagos_venta;
DROP TABLE IF EXISTS cuotas_venta;
DROP TABLE IF EXISTS detalle_venta;
DROP TABLE IF EXISTS ventas;
DROP TABLE IF EXISTS audit_login;
DROP TABLE IF EXISTS secuencias_venta;
DROP TABLE IF EXISTS timbrados;
DROP TABLE IF EXISTS cajas;
DROP VIEW IF EXISTS detalles_producto_con_stock;
DROP TABLE IF EXISTS stocks;
DROP TABLE IF EXISTS mesas;
DROP TABLE IF EXISTS locales;
DROP TABLE IF EXISTS vendedores;
DROP TABLE IF EXISTS proveedores;
DROP TABLE IF EXISTS refresh_tokens;
DROP TABLE IF EXISTS usuarios;
DROP TABLE IF EXISTS ingredientes;
DROP TABLE IF EXISTS detalles_precio;
DROP TABLE IF EXISTS detalles_producto;
DROP TABLE IF EXISTS productos;
DROP TABLE IF EXISTS precios;
DROP TABLE IF EXISTS categorias;
DROP TABLE IF EXISTS marcas;
DROP TABLE IF EXISTS permisos_roles;
DROP TABLE IF EXISTS permisos;
DROP TABLE IF EXISTS roles;
DROP TABLE IF EXISTS clientes;
DROP TABLE IF EXISTS personas;

-- ----------------------------
-- Tabla: refresh_tokens
-- ----------------------------
CREATE TABLE refresh_tokens (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id      INTEGER NOT NULL,
    token_hash   TEXT NOT NULL,
    expires_at   TEXT NOT NULL,
    is_revoked   INTEGER NOT NULL DEFAULT 1,
    fecha_creado TEXT NOT NULL DEFAULT (CURRENT_TIMESTAMP),
    actualizado_por INTEGER,
    FOREIGN KEY (user_id) REFERENCES usuarios (id),
    UNIQUE(token_hash)
);

CREATE INDEX idx_refresh_tokens_user ON refresh_tokens(user_id);

CREATE TABLE personas (
    cedula       INTEGER PRIMARY KEY,
    nombres      TEXT NOT NULL,
    apellidos    TEXT NOT NULL,
    telefono     INTEGER,
    direccion    TEXT,
    nacionalidad TEXT,
    fecha_creado TEXT NOT NULL DEFAULT (CURRENT_TIMESTAMP),
    actualizado_por INTEGER
);

-- ----------------------------
-- Tabla: roles
-- ----------------------------
CREATE TABLE roles (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre       TEXT NOT NULL,
    observacion  TEXT,
    estado       INTEGER NOT NULL,
    fecha_creado TEXT NOT NULL DEFAULT (CURRENT_TIMESTAMP),
    actualizado_por INTEGER
);

-- ----------------------------
-- Tabla: permisos
-- ----------------------------
CREATE TABLE permisos (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre       TEXT NOT NULL,
    estado       INTEGER NOT NULL DEFAULT 1,
    fecha_creado TEXT NOT NULL DEFAULT (CURRENT_TIMESTAMP),
    actualizado_por INTEGER
);

-- ----------------------------
-- Tabla: permisos_roles
-- ----------------------------
CREATE TABLE permisos_roles (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    crear        INTEGER NOT NULL,
    editar       INTEGER NOT NULL,
    eliminar     INTEGER NOT NULL,
    leer         INTEGER NOT NULL,
    id_permisofk INTEGER NOT NULL,
    id_rolfk     INTEGER NOT NULL,
    fecha_creado TEXT NOT NULL DEFAULT (CURRENT_TIMESTAMP),
    actualizado_por INTEGER,
    FOREIGN KEY (id_permisofk) REFERENCES permisos (id),
    FOREIGN KEY (id_rolfk) REFERENCES roles (id)
);

-- ----------------------------
-- Tabla: marcas
-- ----------------------------
CREATE TABLE marcas (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre       TEXT NOT NULL,
    estado       INTEGER NOT NULL,
    fecha_creado TEXT NOT NULL DEFAULT (CURRENT_TIMESTAMP),
    actualizado_por INTEGER
);

-- ----------------------------
-- Tabla: audit_login
-- ----------------------------
CREATE TABLE audit_login (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    fecha        TEXT NOT NULL DEFAULT (CURRENT_TIMESTAMP),
    id_usuariofk   INTEGER,
    resultado    TEXT NOT NULL CHECK (resultado IN ('success', 'fail', 'inactive', 'blocked')),
    motivo       TEXT,
    ip           TEXT NOT NULL,
    user_agent   TEXT CHECK (user_agent IS NULL OR length(user_agent) <= 512),
    request_id   TEXT NOT NULL CHECK (length(request_id) <= 128),
    FOREIGN KEY (id_usuariofk) REFERENCES usuarios (id)
);

CREATE INDEX idx_audit_login_fecha ON audit_login(fecha);
CREATE INDEX idx_audit_login_resultado ON audit_login(resultado);
CREATE INDEX idx_audit_login_usuario ON audit_login(id_usuariofk);

-- Retención: conservar como máximo 180 días; la siguiente escritura elimina
-- los eventos vencidos. La lectura queda reservada al personal autorizado
-- mediante acceso administrativo a la base; la API no expone estos registros.
CREATE TRIGGER trg_audit_login_retention
AFTER INSERT ON audit_login
BEGIN
    DELETE FROM audit_login
    WHERE datetime(fecha) < datetime('now', '-180 days');
END;


-- ----------------------------
-- Tabla: categorias
-- ----------------------------
CREATE TABLE categorias (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre       TEXT NOT NULL,
    descripcion  TEXT,
    fecha_creado TEXT NOT NULL DEFAULT (CURRENT_TIMESTAMP),
    estado       INTEGER NOT NULL,
    actualizado_por INTEGER
);

-- ----------------------------
-- Tabla: precios
-- ----------------------------
CREATE TABLE precios (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    monto        REAL NOT NULL,
    fecha_creado TEXT NOT NULL DEFAULT (CURRENT_TIMESTAMP),
    valido_desde TEXT NOT NULL,
    domingo INTEGER DEFAULT 1,
    lunes INTEGER DEFAULT 1,
    martes INTEGER DEFAULT 1,
    miercoles INTEGER DEFAULT 1,
    jueves INTEGER DEFAULT 1,
    viernes INTEGER DEFAULT 1,
    sabado INTEGER DEFAULT 1,
    valido_hasta TEXT,
    actualizado_por INTEGER
);

-- ----------------------------
-- Tabla: productos
-- ----------------------------
CREATE TABLE productos (
    id             INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre         TEXT NOT NULL,
    descripcion    TEXT,
    estado         INTEGER NOT NULL,
    impuesto       INTEGER NOT NULL,
    pesable        INTEGER NOT NULL DEFAULT 0,
    perecedero     INTEGER NOT NULL DEFAULT 0,
    costeo         INTEGER,
    unidad_medida  TEXT NOT NULL,
    es_ingrediente INTEGER,
    es_comida      INTEGER,
    id_categoriafk INTEGER NOT NULL,
    id_marcafk     INTEGER NOT NULL,
    fecha_creado   TEXT NOT NULL DEFAULT (CURRENT_TIMESTAMP),
    actualizado_por INTEGER,
    FOREIGN KEY (id_categoriafk) REFERENCES categorias (id),
    FOREIGN KEY (id_marcafk) REFERENCES marcas (id)
);

-- ----------------------------
-- Tabla: detalles_producto
-- ----------------------------
CREATE TABLE detalles_producto (
    cod_barra       TEXT PRIMARY KEY,
    unidad_por_lote INTEGER NOT NULL,
    color           TEXT,
    tamanho         INTEGER,
    id_productofk   INTEGER NOT NULL,
    fecha_creado    TEXT NOT NULL DEFAULT (CURRENT_TIMESTAMP),
    actualizado_por INTEGER,
    FOREIGN KEY (id_productofk) REFERENCES productos (id)
);

-- ----------------------------
-- Tabla: detalles_precio
-- ----------------------------
CREATE TABLE detalles_precio (
    id                   INTEGER PRIMARY KEY AUTOINCREMENT,
    id_preciofk          INTEGER NOT NULL,
    id_detalleproductofk TEXT NOT NULL,
    fecha_creado         TEXT NOT NULL DEFAULT (CURRENT_TIMESTAMP),
    actualizado_por INTEGER,
    FOREIGN KEY (id_preciofk) REFERENCES precios (id),
    FOREIGN KEY (id_detalleproductofk) REFERENCES detalles_producto (cod_barra)
);

-- ----------------------------
-- Tabla: ingredientes
-- ----------------------------
CREATE TABLE ingredientes (
    id                        INTEGER PRIMARY KEY AUTOINCREMENT,
    cantidad                  INTEGER NOT NULL,
    unidad_medida             TEXT NOT NULL,
    id_producto_ingredientefk INTEGER NOT NULL,
    id_producto_finalfk       INTEGER NOT NULL,
    fecha_creado              TEXT NOT NULL DEFAULT (CURRENT_TIMESTAMP),
    actualizado_por INTEGER,
    FOREIGN KEY (id_producto_ingredientefk) REFERENCES productos (id),
    FOREIGN KEY (id_producto_finalfk) REFERENCES productos (id)
);

-- ----------------------------
-- Tabla: usuarios
-- ----------------------------
CREATE TABLE usuarios (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    contra       TEXT NOT NULL,
    alias        TEXT NOT NULL,
    estado       INTEGER NOT NULL,
    fecha_creado TEXT NOT NULL DEFAULT (CURRENT_TIMESTAMP),
    id_rolfk     INTEGER NOT NULL,
    id_personafk INTEGER NOT NULL,
    actualizado_por INTEGER,
    FOREIGN KEY (id_rolfk) REFERENCES roles (id),
    FOREIGN KEY (id_personafk) REFERENCES personas (cedula)
);

-- ----------------------------
-- Tabla: proveedores
-- ----------------------------
CREATE TABLE proveedores (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    id_personafk INTEGER NOT NULL,
    razon_social TEXT NOT NULL,
    ruc          INTEGER NOT NULL,
    correo       TEXT,
    estado       INTEGER NOT NULL,
    fecha_creado TEXT NOT NULL DEFAULT (CURRENT_TIMESTAMP),
    actualizado_por INTEGER,
    FOREIGN KEY (id_personafk) REFERENCES personas (cedula)
);

-- ----------------------------
-- Tabla: clientes
-- ----------------------------
CREATE TABLE clientes (
    id             INTEGER PRIMARY KEY AUTOINCREMENT,
    id_personafk   INTEGER NOT NULL,
    ruc            INTEGER,
    razon_social   TEXT,
    persona_fisica INTEGER NOT NULL,
    fecha_creado   TEXT NOT NULL DEFAULT (CURRENT_TIMESTAMP),
    actualizado_por INTEGER,
    FOREIGN KEY (id_personafk) REFERENCES personas (cedula)
);

-- ----------------------------
-- Tabla: vendedores
-- ----------------------------
CREATE TABLE vendedores (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    salario      REAL NOT NULL,
    comision     REAL,
    cod_num      TEXT,
    estado       INTEGER NOT NULL,
    fecha_creado TEXT NOT NULL DEFAULT (CURRENT_TIMESTAMP),
    id_usuariofk INTEGER NOT NULL,
    actualizado_por INTEGER,
    FOREIGN KEY (id_usuariofk) REFERENCES usuarios (id)
);

-- ----------------------------
-- Tabla: locales
-- ----------------------------
CREATE TABLE locales (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre       TEXT NOT NULL,
    direccion    TEXT,
    cod_num      TEXT,
    telefono     TEXT,
    estado       INTEGER NOT NULL DEFAULT 1,
    latitud      REAL,
    longitud     REAL,
    fecha_creado TEXT NOT NULL DEFAULT (CURRENT_TIMESTAMP),
    actualizado_por INTEGER
);

-- ----------------------------
-- Tabla: mesas
-- ----------------------------
CREATE TABLE mesas (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre       TEXT NOT NULL,
    estado       INTEGER DEFAULT 1,
    capacidad    INTEGER NOT NULL,
    id_localfk   INTEGER NOT NULL,
    id_clientefk INTEGER,
    fecha_creado TEXT NOT NULL DEFAULT (CURRENT_TIMESTAMP),
    ocupado_desde TEXT,
    actualizado_por INTEGER,
    FOREIGN KEY (id_localfk) REFERENCES locales (id),
    FOREIGN KEY (id_clientefk) REFERENCES clientes (id)
);

-- ----------------------------
-- Tabla: stocks
-- ----------------------------
CREATE TABLE stocks (
    id                   INTEGER PRIMARY KEY AUTOINCREMENT,
    cant_deposito        INTEGER NOT NULL,
    cant_mostrador       INTEGER NOT NULL,
    cant_reservado       INTEGER NOT NULL,
    lote                 TEXT,
    fecha_vencimiento    TEXT,
    id_detalleproductofk TEXT NOT NULL,
    id_localfk           INTEGER NOT NULL,
    fecha_creado         TEXT NOT NULL DEFAULT (CURRENT_TIMESTAMP),
    actualizado_por INTEGER,
    FOREIGN KEY (id_detalleproductofk) REFERENCES detalles_producto (cod_barra),
    FOREIGN KEY (id_localfk) REFERENCES locales (id)
);

-- Vista de detalles de producto con stock disponible
CREATE VIEW detalles_producto_con_stock AS
SELECT
    dp.cod_barra,
    dp.unidad_por_lote,
    dp.color,
    dp.tamanho,
    dp.id_productofk,
    dp.fecha_creado,
    COALESCE(
        SUM(COALESCE(s.cant_mostrador, 0) + COALESCE(s.cant_deposito, 0)),
        0
    ) AS stock_total
FROM detalles_producto AS dp
LEFT JOIN stocks AS s ON s.id_detalleproductofk = dp.cod_barra
GROUP BY
    dp.cod_barra,
    dp.unidad_por_lote,
    dp.color,
    dp.tamanho,
    dp.id_productofk,
    dp.fecha_creado;

-- ----------------------------
-- Tabla: cajas
-- ----------------------------
CREATE TABLE cajas (
    id             INTEGER PRIMARY KEY AUTOINCREMENT,
    fecha_creado   TEXT NOT NULL DEFAULT (CURRENT_TIMESTAMP),
    fecha_cierre   TEXT,
    monto_apertura REAL NOT NULL,
    monto_cierre   REAL,
    id_usuariofk   INTEGER NOT NULL,
    actualizado_por INTEGER,
    FOREIGN KEY (id_usuariofk) REFERENCES usuarios (id)
);

-- ----------------------------
-- Tabla: timbrados
-- ----------------------------
CREATE TABLE timbrados (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    nro_timbrado TEXT NOT NULL,
    fin_vigencia TEXT NOT NULL,
    fecha_creado TEXT NOT NULL DEFAULT (CURRENT_TIMESTAMP),
    actualizado_por INTEGER
);

-- ----------------------------
-- Tabla: secuencias_venta
-- ----------------------------
CREATE TABLE secuencias_venta (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    id_localfk    INTEGER,
    id_vendedorfk INTEGER,
    id_timbradofk INTEGER,
    ultimo_nro    INTEGER NOT NULL DEFAULT 0,
    actualizado_por INTEGER,
    FOREIGN KEY (id_localfk) REFERENCES locales (id),
    FOREIGN KEY (id_vendedorfk) REFERENCES vendedores (id),
    FOREIGN KEY (id_timbradofk) REFERENCES timbrados (id)
);

-- ----------------------------
-- Tabla: ventas
-- ----------------------------
CREATE TABLE ventas (
    id                    INTEGER PRIMARY KEY AUTOINCREMENT,
    fecha                 TEXT NOT NULL,
    total_cuotas          INTEGER,
    monto_entrega         REAL DEFAULT 0,
    tipo_credito          INTEGER,
    estado                INTEGER NOT NULL,
    cod_num               TEXT,
    clima                 INTEGER,
    temperatura           INTEGER,
    humedad               INTEGER,
    velocidad_viento      REAL,
    lluvia                REAL,
    precipitaciones       REAL,
    evento_festivo        INTEGER,
    cantidad_personas     INTEGER,
    ocupacion             TEXT,
    id_clientefk          INTEGER NOT NULL,
    id_localfk            INTEGER NOT NULL,
    id_cajafk             INTEGER,
    id_cobradorfk         INTEGER,
    id_secuencias_ventafk INTEGER NOT NULL,
    fecha_creado          TEXT NOT NULL DEFAULT (CURRENT_TIMESTAMP),
    actualizado_por INTEGER,
    FOREIGN KEY (id_clientefk) REFERENCES clientes (id),
    FOREIGN KEY (id_localfk) REFERENCES locales (id),
    FOREIGN KEY (id_cajafk) REFERENCES cajas (id)
);

-- ----------------------------
-- Tabla: detalle_venta
-- ----------------------------
CREATE TABLE detalle_venta (
    id                   INTEGER PRIMARY KEY AUTOINCREMENT,
    cantidad             INTEGER NOT NULL,
    precio               REAL NOT NULL,
    descuento            REAL,
    id_detalleproductofk TEXT NOT NULL,
    id_ventafk           INTEGER NOT NULL,
    fecha_creado         TEXT NOT NULL DEFAULT (CURRENT_TIMESTAMP),
    actualizado_por INTEGER,
    FOREIGN KEY (id_detalleproductofk) REFERENCES detalles_producto (cod_barra),
    FOREIGN KEY (id_ventafk) REFERENCES ventas (id)
);

-- ----------------------------
-- Tabla: cuotas_venta
-- ----------------------------
CREATE TABLE cuotas_venta (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    estado       INTEGER NOT NULL DEFAULT 1,
    monto        REAL,
    fecha        TEXT NOT NULL,
    descuento    REAL,
    interes      INTEGER,
    id_ventafk   INTEGER,
    id_usuariofk INTEGER,
    fecha_creado TEXT NOT NULL DEFAULT (CURRENT_TIMESTAMP),
    actualizado_por INTEGER,
    FOREIGN KEY (id_ventafk) REFERENCES ventas (id)
);

-- ----------------------------
-- Tabla: pagos_venta
-- ----------------------------
CREATE TABLE pagos_venta (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    estado       INTEGER NOT NULL DEFAULT 1,
    tipo         INTEGER DEFAULT 1,
    monto        REAL NOT NULL,
    fecha        TEXT NOT NULL,
    id_ventafk   INTEGER,
    id_cajafk    INTEGER,
    fecha_creado TEXT NOT NULL DEFAULT (CURRENT_TIMESTAMP),
    actualizado_por INTEGER,
    FOREIGN KEY (id_cajafk) REFERENCES cajas (id),
    FOREIGN KEY (id_ventafk) REFERENCES ventas (id)
);

-- ----------------------------
-- Tabla: compras
-- ----------------------------
CREATE TABLE compras (
    id             INTEGER PRIMARY KEY AUTOINCREMENT,
    nro            TEXT,
    id_localfk     INTEGER NOT NULL,
    fecha          TEXT NOT NULL,
    estado         INTEGER NOT NULL,
    monto_entrega  REAL DEFAULT 0,
    total_cuotas   INTEGER,
    tipo_credito   INTEGER NOT NULL,
    fecha_creado   TEXT NOT NULL DEFAULT (CURRENT_TIMESTAMP),
    id_proveedorfk INTEGER NOT NULL,
    id_cajafk      INTEGER NOT NULL,
    actualizado_por INTEGER,
    FOREIGN KEY (id_cajafk) REFERENCES cajas (id),
    FOREIGN KEY (id_localfk) REFERENCES locales (id),
    FOREIGN KEY (id_proveedorfk) REFERENCES proveedores (id)
);

-- ----------------------------
-- Tabla: detalle_compra
-- ----------------------------
CREATE TABLE detalle_compra (
    id_detalle_compra INTEGER PRIMARY KEY AUTOINCREMENT,
    cantidad          INTEGER NOT NULL,
    precio            REAL NOT NULL,
    id_comprafk       INTEGER NOT NULL,
    id_stockfk        INTEGER NOT NULL,
    fecha_creado      TEXT NOT NULL DEFAULT (CURRENT_TIMESTAMP),
    actualizado_por INTEGER,
    FOREIGN KEY (id_comprafk) REFERENCES compras (id),
    FOREIGN KEY (id_stockfk) REFERENCES stocks (id)
);

-- ----------------------------
-- Tabla: egresos
-- ----------------------------
CREATE TABLE egresos (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    estado       INTEGER NOT NULL DEFAULT 1,
    monto        REAL NOT NULL,
    descripcion  TEXT,
    fecha        TEXT NOT NULL,
    id_cajafk    INTEGER,
    fecha_creado TEXT NOT NULL DEFAULT (CURRENT_TIMESTAMP),
    actualizado_por INTEGER,
    FOREIGN KEY (id_cajafk) REFERENCES cajas (id)
);

-- ----------------------------
-- Tabla: ordenes
-- ----------------------------
CREATE TABLE ordenes (
    id                   INTEGER PRIMARY KEY AUTOINCREMENT,
    estado               INTEGER NOT NULL DEFAULT 1, -- 
    cantidad             INTEGER NOT NULL DEFAULT 1,
    observacion          TEXT,
    id_mesafk            INTEGER NOT NULL,
    id_usuariofk         INTEGER,
    id_clientefk         INTEGER,
    id_detalleproductofk TEXT,
    id_preciofk          INTEGER,
    tipo                 INTEGER NOT NULL DEFAULT 1,
    estado_impresion     TEXT NOT NULL DEFAULT 'PENDIENTE',
    last_print_error     TEXT,
    fecha_creado         TEXT NOT NULL DEFAULT (CURRENT_TIMESTAMP),
    actualizado_por INTEGER,
    FOREIGN KEY (id_mesafk) REFERENCES mesas (id),
    FOREIGN KEY (id_preciofk) REFERENCES precios (id),
    FOREIGN KEY (id_detalleproductofk) REFERENCES detalles_producto (cod_barra),
    CHECK (estado_impresion IN ('PENDIENTE', 'IMPRESO', 'FALLO'))
);

-- ----------------------------
-- Tabla: reservas
-- ----------------------------
CREATE TABLE reservas (
    id                INTEGER PRIMARY KEY AUTOINCREMENT,
    estado            INTEGER NOT NULL DEFAULT 1,
    cantidad_personas INTEGER NOT NULL DEFAULT 1,
    observacion       TEXT,
    fecha_reserva     TEXT NOT NULL,
    tiempo_estimado   TEXT,
    tiempo_ocupacion  TEXT,
    id_mesafk         INTEGER NOT NULL,
    id_usuariofk      INTEGER,
    id_clientefk      INTEGER,
    fecha_creado      TEXT NOT NULL DEFAULT (CURRENT_TIMESTAMP),
    actualizado_por INTEGER,
    FOREIGN KEY (id_mesafk) REFERENCES mesas (id),
    FOREIGN KEY (id_clientefk) REFERENCES clientes (id)
);

-- ----------------------------
-- Tabla: cuotas_compra
-- ----------------------------
CREATE TABLE cuotas_compra (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    estado       INTEGER NOT NULL DEFAULT 1,
    monto        REAL,
    fecha        TEXT NOT NULL,
    descuento    REAL,
    interes      INTEGER,
    id_comprafk  INTEGER,
    id_usuariofk INTEGER,
    fecha_creado TEXT NOT NULL DEFAULT (CURRENT_TIMESTAMP),
    actualizado_por INTEGER,
    FOREIGN KEY (id_comprafk) REFERENCES compras (id)
);

-- ----------------------------
-- Tabla: pagos_compra
-- ----------------------------
CREATE TABLE pagos_compra (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    estado       INTEGER NOT NULL DEFAULT 1,
    monto        REAL,
    fecha        TEXT NOT NULL,
    tipo         INTEGER DEFAULT 1,
    id_comprafk  INTEGER,
    id_cajafk    INTEGER,
    fecha_creado TEXT NOT NULL DEFAULT (CURRENT_TIMESTAMP),
    actualizado_por INTEGER,
    FOREIGN KEY (id_cajafk) REFERENCES cajas (id),
    FOREIGN KEY (id_comprafk) REFERENCES compras (id)
);

-- ----------------------------
-- Triggers (Automatización en Turso)
-- ----------------------------
DROP TRIGGER IF EXISTS trg_crear_mesa_delivery;
CREATE TRIGGER trg_crear_mesa_delivery
AFTER INSERT ON locales
FOR EACH ROW
BEGIN
    INSERT INTO mesas (nombre, estado, capacidad, id_localfk, actualizado_por)
    VALUES ('Delivery/Retiro', 1, 0, NEW.id, NEW.actualizado_por);
END;

-- ----------------------------
-- Datos Iniciales      
-- ----------------------------
INSERT INTO categorias (id, nombre, descripcion, estado) VALUES
(1, 'Hamburguesas', 'Hamburguesas clásicas y especiales de línea simple', 1),
(2, 'Electrónica', 'Productos electrónicos y gadgets', 1),
(3, 'Alimentos', 'Productos perecederos y secos', 1);

INSERT INTO marcas (id, nombre, estado) VALUES
(1, 'Sin Marca', 1),
(2, 'MarcaX', 1),
(3, 'MarcaY', 1);

INSERT INTO personas (cedula, nombres, apellidos, telefono, direccion, nacionalidad) VALUES
(1, 'Cliente', 'Ocasional', NULL, NULL, 'Paraguay'),
(4360067, 'Alejandro', 'Alvarez', NULL, NULL, 'Paraguay'),
(2, 'Ana', 'Lopez', 255111222, 'Calle Falsa 123', 'Paraguay'),
(3, 'Pedro', 'Gomez', 255333444, 'Av. Siempre Viva 456', 'Paraguay');

INSERT INTO roles (id, nombre, observacion, estado) VALUES
(1, 'Admin', 'Acceso Total', 1),
(2, 'Vendedor', 'Ventas y atención en tienda', 1);

INSERT INTO permisos (id, nombre, estado) VALUES
(1, 'Usuarios', 1), (2, 'Roles', 1), (3, 'Permisos_roles', 1),
(4, 'Productos', 1), (5, 'Categorias', 1), (6, 'Marcas', 1),
(7, 'Precios', 1), (8, 'Ingredientes', 1), (9, 'Clientes', 1),
(10, 'Proveedores', 1), (11, 'Vendedores', 1), (12, 'Locales', 1),
(13, 'Mesas', 1), (14, 'Stocks', 1), (15, 'Cajas', 1),
(16, 'Ventas', 1), (17, 'Cuotas_venta', 1), (18, 'Pagos_venta', 1),
(19, 'Compras', 1), (20, 'Cuotas_compra', 1), (21, 'Pagos_compra', 1),
(22, 'Egresos', 1), (23, 'Ordenes', 1), (24, 'Reservas', 1),
(25, 'Timbrados', 1), (26, 'Personas', 1), (27, 'Permisos', 1);

INSERT INTO permisos_roles (crear, editar, eliminar, leer, id_permisofk, id_rolfk)
SELECT 
    1 AS crear,
    1 AS editar,
    1 AS eliminar,
    1 AS leer,
    p.id AS id_permisofk,
    r.id AS id_rolfk
FROM permisos p
CROSS JOIN roles r
WHERE NOT EXISTS (
    SELECT 1 
    FROM permisos_roles pr
    WHERE pr.id_permisofk = p.id AND pr.id_rolfk = r.id
);

INSERT INTO usuarios (id, contra, alias, estado, id_rolfk, id_personafk) VALUES
(1, 'scrypt$pQDitONnZE/sjyQuLA373w==$3qTf0pWmVEm36W5957vaqUXTmH8dTbjsB65un1+sd3o=', 'admin', 1, 1, 4360067);

-- Insertar nuevos clientes
INSERT INTO clientes (id, id_personafk, persona_fisica) VALUES
(1, 1, 1),
(2, 2, 1),
(3, 3, 1);

INSERT INTO vendedores (id, salario, comision, cod_num, estado, id_usuariofk) VALUES
(1, 2500000, 5, NULL, 1, 1);

INSERT INTO locales (id, nombre, direccion, telefono, estado) VALUES
(1, 'Central', NULL, NULL, 1);

INSERT INTO timbrados (id, nro_timbrado, fin_vigencia) VALUES
(1, '001-001-0000001', '2099-12-31');

-- Insertar producto 1 (Electrónica)
INSERT INTO productos (id, nombre, descripcion, estado, impuesto, pesable, perecedero, costeo, unidad_medida, es_ingrediente, es_comida, id_categoriafk, id_marcafk, fecha_creado, actualizado_por) VALUES
(1, 'Basic', 'Producto básico de hamburguesería', 1, 10, 0, 0, 1000, 'unidad', 0, 1, 1, 1, CURRENT_TIMESTAMP, 1);

-- Insertar detalle de producto 1
INSERT INTO detalles_producto (cod_barra, unidad_por_lote, color, tamanho, id_productofk) VALUES
('1234567890123', 1, 'Negro', 1, 1);

-- Insertar precio para producto 1 (Valor base)
INSERT INTO precios (id, monto, fecha_creado, valido_desde, domingo, lunes, martes, miercoles, jueves, viernes, sabado, valido_hasta, actualizado_por) VALUES
(1, 1200.00, CURRENT_TIMESTAMP, '2026-01-01', 1, 1, 1, 1, 1, 1, 1, NULL, 1);

-- Insertar detalle precio para producto 1
INSERT INTO detalles_precio (id_preciofk, id_detalleproductofk) VALUES
(1, '1234567890123');


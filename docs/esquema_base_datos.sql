-- ============================================================
-- SCRIPT SQL: Esquema de Base de Datos del Sistema de Facturación
-- Motor: SQLite (compatible con PostgreSQL, MySQL, Oracle)
-- ============================================================

-- Tabla: clientes
-- Almacena la información de los clientes registrados
CREATE TABLE IF NOT EXISTS clientes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre_razon_social TEXT NOT NULL,
    identificacion_nit TEXT UNIQUE NOT NULL,
    correo_electronico TEXT NOT NULL,
    direccion TEXT NOT NULL,
    telefono TEXT NOT NULL,
    estado TEXT DEFAULT 'activo' CHECK(estado IN ('activo', 'inactivo', 'bloqueado_por_mora'))
);

-- Tabla: productos
-- Almacena los productos/servicios disponibles para facturar
CREATE TABLE IF NOT EXISTS productos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    codigo TEXT UNIQUE NOT NULL,
    descripcion TEXT NOT NULL,
    precio_unitario REAL NOT NULL CHECK(precio_unitario > 0),
    stock_disponible INTEGER NOT NULL DEFAULT 0 CHECK(stock_disponible >= 0),
    tipo_impuesto_iva REAL NOT NULL DEFAULT 0.19 CHECK(tipo_impuesto_iva >= 0)
);

-- Tabla: facturas
-- Almacena las facturas emitidas
CREATE TABLE IF NOT EXISTS facturas (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    cliente_id INTEGER NOT NULL,
    fecha_emision TEXT NOT NULL,
    subtotal_general REAL NOT NULL DEFAULT 0,
    impuestos_general REAL NOT NULL DEFAULT 0,
    total_general REAL NOT NULL DEFAULT 0,
    estado TEXT DEFAULT 'emitida' CHECK(estado IN ('emitida', 'anulada')),
    FOREIGN KEY (cliente_id) REFERENCES clientes(id)
);

-- Tabla: lineas_factura
-- Almacena cada línea de producto dentro de una factura
CREATE TABLE IF NOT EXISTS lineas_factura (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    factura_id INTEGER NOT NULL,
    producto_id INTEGER NOT NULL,
    cantidad INTEGER NOT NULL CHECK(cantidad > 0),
    subtotal REAL NOT NULL,
    impuesto REAL NOT NULL,
    total_linea REAL NOT NULL,
    FOREIGN KEY (factura_id) REFERENCES facturas(id),
    FOREIGN KEY (producto_id) REFERENCES productos(id)
);

-- ============================================================
-- NOTAS SOBRE PORTABILIDAD ENTRE MOTORES DE BASE DE DATOS
-- ============================================================
-- 
-- SQLite → PostgreSQL:
--   - INTEGER PRIMARY KEY AUTOINCREMENT → SERIAL PRIMARY KEY
--   - TEXT → VARCHAR(255)
--   - REAL → DECIMAL(10,2)
--
-- SQLite → MySQL:
--   - INTEGER PRIMARY KEY AUTOINCREMENT → INT AUTO_INCREMENT PRIMARY KEY
--   - TEXT → VARCHAR(255)
--   - REAL → DECIMAL(10,2)
--
-- SQLite → Oracle:
--   - INTEGER PRIMARY KEY AUTOINCREMENT → NUMBER GENERATED ALWAYS AS IDENTITY
--   - TEXT → VARCHAR2(255)
--   - REAL → NUMBER(10,2)
--
-- Solo la Capa de Repositorio necesita estos cambios.
-- Las capas de Negocio, Aplicación y Presentación NO se ven afectadas.
-- ============================================================
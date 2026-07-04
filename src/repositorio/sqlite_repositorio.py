"""
Capa de Repositorio (Datos) - Implementación con SQLite
Esta es la ÚNICA capa que conoce los detalles de la base de datos.
Si cambiamos de SQLite a PostgreSQL, solo modificamos esta clase.
"""
import sqlite3
from datetime import datetime
from typing import List, Optional

from src.negocio.cliente import Cliente, EstadoCliente
from src.negocio.producto import Producto
from src.negocio.factura import Factura, LineaFactura, EstadoFactura
from .interfaces import IClienteRepositorio, IProductoRepositorio, IFacturaRepositorio


class SQLiteRepositorio:
    """Gestor de conexión SQLite."""
    
    def __init__(self, db_path: str = "facturacion.db"):
        self.db_path = db_path
        self._inicializar_tablas()
    
    def _get_connection(self):
        return sqlite3.connect(self.db_path)
    
    def _inicializar_tablas(self):
        """Crear tablas si no existen."""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS clientes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nombre_razon_social TEXT NOT NULL,
                identificacion_nit TEXT UNIQUE NOT NULL,
                correo_electronico TEXT NOT NULL,
                direccion TEXT NOT NULL,
                telefono TEXT NOT NULL,
                estado TEXT DEFAULT 'activo'
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS productos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                codigo TEXT UNIQUE NOT NULL,
                descripcion TEXT NOT NULL,
                precio_unitario REAL NOT NULL,
                stock_disponible INTEGER NOT NULL DEFAULT 0,
                tipo_impuesto_iva REAL NOT NULL DEFAULT 0.19
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS facturas (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                cliente_id INTEGER NOT NULL,
                fecha_emision TEXT NOT NULL,
                subtotal_general REAL NOT NULL DEFAULT 0,
                impuestos_general REAL NOT NULL DEFAULT 0,
                total_general REAL NOT NULL DEFAULT 0,
                estado TEXT DEFAULT 'emitida',
                FOREIGN KEY (cliente_id) REFERENCES clientes(id)
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS lineas_factura (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                factura_id INTEGER NOT NULL,
                producto_id INTEGER NOT NULL,
                cantidad INTEGER NOT NULL,
                subtotal REAL NOT NULL,
                impuesto REAL NOT NULL,
                total_linea REAL NOT NULL,
                FOREIGN KEY (factura_id) REFERENCES facturas(id),
                FOREIGN KEY (producto_id) REFERENCES productos(id)
            )
        ''')
        
        conn.commit()
        conn.close()


class ClienteRepositorioSQLite(IClienteRepositorio):
    """Implementación de repositorio de clientes con SQLite."""
    
    def __init__(self, db_manager: SQLiteRepositorio):
        self.db = db_manager
    
    def guardar(self, cliente: Cliente) -> Cliente:
        conn = self.db._get_connection()
        cursor = conn.cursor()
        cursor.execute(
            """INSERT INTO clientes (nombre_razon_social, identificacion_nit, 
               correo_electronico, direccion, telefono, estado)
               VALUES (?, ?, ?, ?, ?, ?)""",
            (cliente.nombre_razon_social, cliente.identificacion_nit,
             cliente.correo_electronico, cliente.direccion, cliente.telefono,
             cliente.estado.value)
        )
        cliente.id = cursor.lastrowid
        conn.commit()
        conn.close()
        return cliente
    
    def buscar_por_id(self, id: int) -> Optional[Cliente]:
        conn = self.db._get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM clientes WHERE id = ?", (id,))
        row = cursor.fetchone()
        conn.close()
        return self._row_to_cliente(row) if row else None
    
    def buscar_por_nit(self, nit: str) -> Optional[Cliente]:
        conn = self.db._get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM clientes WHERE identificacion_nit = ?", (nit,))
        row = cursor.fetchone()
        conn.close()
        return self._row_to_cliente(row) if row else None
    
    def listar_todos(self) -> List[Cliente]:
        conn = self.db._get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM clientes")
        rows = cursor.fetchall()
        conn.close()
        return [self._row_to_cliente(row) for row in rows]
    
    def actualizar(self, cliente: Cliente) -> Cliente:
        conn = self.db._get_connection()
        cursor = conn.cursor()
        cursor.execute(
            """UPDATE clientes SET nombre_razon_social=?, identificacion_nit=?,
               correo_electronico=?, direccion=?, telefono=?, estado=?
               WHERE id=?""",
            (cliente.nombre_razon_social, cliente.identificacion_nit,
             cliente.correo_electronico, cliente.direccion, cliente.telefono,
             cliente.estado.value, cliente.id)
        )
        conn.commit()
        conn.close()
        return cliente
    
    def _row_to_cliente(self, row) -> Cliente:
        return Cliente(
            id=row[0],
            nombre_razon_social=row[1],
            identificacion_nit=row[2],
            correo_electronico=row[3],
            direccion=row[4],
            telefono=row[5],
            estado=EstadoCliente(row[6])
        )


class ProductoRepositorioSQLite(IProductoRepositorio):
    """Implementación de repositorio de productos con SQLite."""
    
    def __init__(self, db_manager: SQLiteRepositorio):
        self.db = db_manager
    
    def guardar(self, producto: Producto) -> Producto:
        conn = self.db._get_connection()
        cursor = conn.cursor()
        cursor.execute(
            """INSERT INTO productos (codigo, descripcion, precio_unitario, 
               stock_disponible, tipo_impuesto_iva)
               VALUES (?, ?, ?, ?, ?)""",
            (producto.codigo, producto.descripcion, producto.precio_unitario,
             producto.stock_disponible, producto.tipo_impuesto_iva)
        )
        producto.id = cursor.lastrowid
        conn.commit()
        conn.close()
        return producto
    
    def buscar_por_id(self, id: int) -> Optional[Producto]:
        conn = self.db._get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM productos WHERE id = ?", (id,))
        row = cursor.fetchone()
        conn.close()
        return self._row_to_producto(row) if row else None
    
    def buscar_por_codigo(self, codigo: str) -> Optional[Producto]:
        conn = self.db._get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM productos WHERE codigo = ?", (codigo,))
        row = cursor.fetchone()
        conn.close()
        return self._row_to_producto(row) if row else None
    
    def listar_todos(self) -> List[Producto]:
        conn = self.db._get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM productos")
        rows = cursor.fetchall()
        conn.close()
        return [self._row_to_producto(row) for row in rows]
    
    def actualizar_stock(self, producto_id: int, nueva_cantidad: int) -> bool:
        conn = self.db._get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "UPDATE productos SET stock_disponible = ? WHERE id = ?",
            (nueva_cantidad, producto_id)
        )
        conn.commit()
        affected = cursor.rowcount
        conn.close()
        return affected > 0
    
    def _row_to_producto(self, row) -> Producto:
        return Producto(
            id=row[0],
            codigo=row[1],
            descripcion=row[2],
            precio_unitario=row[3],
            stock_disponible=row[4],
            tipo_impuesto_iva=row[5]
        )


class FacturaRepositorioSQLite(IFacturaRepositorio):
    """Implementación de repositorio de facturas con SQLite."""
    
    def __init__(self, db_manager: SQLiteRepositorio, 
                 cliente_repo: ClienteRepositorioSQLite,
                 producto_repo: ProductoRepositorioSQLite):
        self.db = db_manager
        self.cliente_repo = cliente_repo
        self.producto_repo = producto_repo
    
    def guardar(self, factura: Factura) -> Factura:
        conn = self.db._get_connection()
        cursor = conn.cursor()
        
        # Guardar factura
        cursor.execute(
            """INSERT INTO facturas (cliente_id, fecha_emision, subtotal_general,
               impuestos_general, total_general, estado)
               VALUES (?, ?, ?, ?, ?, ?)""",
            (factura.cliente.id, factura.fecha_emision.isoformat(),
             factura.subtotal_general, factura.impuestos_general,
             factura.total_general, factura.estado.value)
        )
        factura.id = cursor.lastrowid
        
        # Guardar líneas de factura
        for linea in factura.lineas:
            cursor.execute(
                """INSERT INTO lineas_factura (factura_id, producto_id, cantidad,
                   subtotal, impuesto, total_linea)
                   VALUES (?, ?, ?, ?, ?, ?)""",
                (factura.id, linea.producto.id, linea.cantidad,
                 linea.subtotal, linea.impuesto, linea.total_linea)
            )
        
        conn.commit()
        conn.close()
        return factura
    
    def buscar_por_id(self, id: int) -> Optional[Factura]:
        conn = self.db._get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM facturas WHERE id = ?", (id,))
        row = cursor.fetchone()
        conn.close()
        return self._row_to_factura(row) if row else None
    
    def buscar_por_cliente(self, cliente_id: int) -> List[Factura]:
        conn = self.db._get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM facturas WHERE cliente_id = ?", (cliente_id,))
        rows = cursor.fetchall()
        conn.close()
        return [self._row_to_factura(row) for row in rows]
    
    def buscar_por_rango_fecha(self, fecha_inicio: datetime, fecha_fin: datetime) -> List[Factura]:
        conn = self.db._get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "SELECT * FROM facturas WHERE fecha_emision BETWEEN ? AND ?",
            (fecha_inicio.isoformat(), fecha_fin.isoformat())
        )
        rows = cursor.fetchall()
        conn.close()
        return [self._row_to_factura(row) for row in rows]
    
    def anular(self, factura_id: int) -> bool:
        conn = self.db._get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "UPDATE facturas SET estado = 'anulada' WHERE id = ?",
            (factura_id,)
        )
        conn.commit()
        affected = cursor.rowcount
        conn.close()
        return affected > 0
    
    def listar_todas(self) -> List[Factura]:
        conn = self.db._get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM facturas")
        rows = cursor.fetchall()
        conn.close()
        return [self._row_to_factura(row) for row in rows]
    
    def _row_to_factura(self, row) -> Factura:
        cliente = self.cliente_repo.buscar_por_id(row[1])
        factura = Factura(
            id=row[0],
            cliente=cliente,
            fecha_emision=datetime.fromisoformat(row[2]),
            subtotal_general=row[3],
            impuestos_general=row[4],
            total_general=row[5],
            estado=EstadoFactura(row[6])
        )
        
        # Cargar líneas de factura
        conn = self.db._get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM lineas_factura WHERE factura_id = ?", (row[0],))
        lineas_rows = cursor.fetchall()
        conn.close()
        
        for lr in lineas_rows:
            producto = self.producto_repo.buscar_por_id(lr[2])
            linea = LineaFactura(producto=producto, cantidad=lr[3])
            factura.lineas.append(linea)
        
        return factura
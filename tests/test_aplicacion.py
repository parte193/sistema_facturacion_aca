"""
Tests de integración para la Capa de Aplicación
"""
import unittest
import os
from datetime import datetime

from src.negocio.cliente import Cliente, EstadoCliente
from src.negocio.producto import Producto
from src.negocio.factura import EstadoFactura
from src.negocio.exceptions import ClienteNoActivoException, StockInsuficienteException
from src.repositorio.sqlite_repositorio import (
    SQLiteRepositorio, ClienteRepositorioSQLite,
    ProductoRepositorioSQLite, FacturaRepositorioSQLite
)
from src.aplicacion.servicios import FacturacionServicio


class TestFacturacionServicio(unittest.TestCase):
    """Tests de integración del servicio de facturación."""
    
    def setUp(self):
        """Configurar base de datos de prueba en memoria."""
        self.db_path = "test_facturacion.db"
        # Eliminar DB de prueba si existe
        if os.path.exists(self.db_path):
            os.remove(self.db_path)
        
        self.db_manager = SQLiteRepositorio(self.db_path)
        self.cliente_repo = ClienteRepositorioSQLite(self.db_manager)
        self.producto_repo = ProductoRepositorioSQLite(self.db_manager)
        self.factura_repo = FacturaRepositorioSQLite(
            self.db_manager, self.cliente_repo, self.producto_repo
        )
        self.servicio = FacturacionServicio(
            self.cliente_repo, self.producto_repo, self.factura_repo
        )
        
        # Crear datos de prueba
        self.cliente = Cliente(
            id=0, nombre_razon_social="Empresa Test",
            identificacion_nit="999888777", correo_electronico="test@test.com",
            direccion="Calle Test", telefono="3000000000",
            estado=EstadoCliente.ACTIVO
        )
        self.cliente = self.cliente_repo.guardar(self.cliente)
        
        self.producto = Producto(
            id=0, codigo="TEST001", descripcion="Producto Test",
            precio_unitario=100.00, stock_disponible=50,
            tipo_impuesto_iva=0.19
        )
        self.producto = self.producto_repo.guardar(self.producto)
    
    def tearDown(self):
        """Limpiar base de datos de prueba."""
        if os.path.exists(self.db_path):
            os.remove(self.db_path)
    
    def test_crear_factura_exitosa(self):
        """Crear una factura exitosamente."""
        items = [{"producto_id": self.producto.id, "cantidad": 5}]
        factura = self.servicio.crear_factura(self.cliente.id, items)
        
        self.assertIsNotNone(factura)
        self.assertEqual(factura.cliente.id, self.cliente.id)
        self.assertEqual(len(factura.lineas), 1)
        self.assertEqual(factura.estado, EstadoFactura.EMITIDA)
        
        # Verificar que el stock se actualizó
        producto_actualizado = self.producto_repo.buscar_por_id(self.producto.id)
        self.assertEqual(producto_actualizado.stock_disponible, 45)
    
    def test_crear_factura_cliente_inactivo(self):
        """No permitir facturar a cliente inactivo."""
        cliente_inactivo = Cliente(
            id=0, nombre_razon_social="Cliente Inactivo",
            identificacion_nit="111222333", correo_electronico="inactive@test.com",
            direccion="Calle Inactiva", telefono="3001112223",
            estado=EstadoCliente.INACTIVO
        )
        cliente_inactivo = self.cliente_repo.guardar(cliente_inactivo)
        
        items = [{"producto_id": self.producto.id, "cantidad": 1}]
        
        with self.assertRaises(ClienteNoActivoException):
            self.servicio.crear_factura(cliente_inactivo.id, items)
    
    def test_crear_factura_stock_insuficiente(self):
        """No permitir facturar sin stock suficiente."""
        items = [{"producto_id": self.producto.id, "cantidad": 100}]
        
        with self.assertRaises(StockInsuficienteException):
            self.servicio.crear_factura(self.cliente.id, items)
    
    def test_anular_factura(self):
        """Anular una factura y restaurar stock."""
        items = [{"producto_id": self.producto.id, "cantidad": 10}]
        factura = self.servicio.crear_factura(self.cliente.id, items)
        
        # Verificar stock descontado
        producto = self.producto_repo.buscar_por_id(self.producto.id)
        self.assertEqual(producto.stock_disponible, 40)
        
        # Anular factura
        self.servicio.anular_factura(factura.id)
        
        # Verificar stock restaurado
        producto = self.producto_repo.buscar_por_id(self.producto.id)
        self.assertEqual(producto.stock_disponible, 50)
    
    def test_consultar_historial_cliente(self):
        """Consultar historial de facturación por cliente."""
        items = [{"producto_id": self.producto.id, "cantidad": 2}]
        self.servicio.crear_factura(self.cliente.id, items)
        self.servicio.crear_factura(self.cliente.id, items)
        
        facturas = self.servicio.consultar_historial_cliente(self.cliente.id)
        self.assertEqual(len(facturas), 2)
    
    def test_consultar_por_rango_fecha(self):
        """Consultar facturas por rango de fechas."""
        items = [{"producto_id": self.producto.id, "cantidad": 3}]
        self.servicio.crear_factura(self.cliente.id, items)
        
        fecha_inicio = datetime.now().replace(hour=0, minute=0, second=0)
        fecha_fin = datetime.now().replace(hour=23, minute=59, second=59)
        
        facturas = self.servicio.consultar_por_rango_fecha(fecha_inicio, fecha_fin)
        self.assertEqual(len(facturas), 1)


if __name__ == "__main__":
    unittest.main()
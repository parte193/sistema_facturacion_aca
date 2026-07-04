"""
Tests unitarios para la Capa de Negocio (Dominio)
"""
import unittest
from datetime import datetime

from src.negocio.cliente import Cliente, EstadoCliente
from src.negocio.producto import Producto
from src.negocio.factura import Factura, LineaFactura, EstadoFactura
from src.negocio.exceptions import (
    StockInsuficienteException,
    FacturaYaAnuladaException
)


class TestCliente(unittest.TestCase):
    """Tests para la entidad Cliente."""
    
    def setUp(self):
        self.cliente_activo = Cliente(
            id=1, nombre_razon_social="Empresa ABC", 
            identificacion_nit="123456789", 
            correo_electronico="contacto@abc.com",
            direccion="Calle 123", telefono="3001234567",
            estado=EstadoCliente.ACTIVO
        )
        self.cliente_inactivo = Cliente(
            id=2, nombre_razon_social="Empresa XYZ",
            identificacion_nit="987654321",
            correo_electronico="contacto@xyz.com",
            direccion="Calle 456", telefono="3009876543",
            estado=EstadoCliente.INACTIVO
        )
        self.cliente_bloqueado = Cliente(
            id=3, nombre_razon_social="Empresa DEF",
            identificacion_nit="111222333",
            correo_electronico="contacto@def.com",
            direccion="Calle 789", telefono="3001112223",
            estado=EstadoCliente.BLOQUEADO_MORA
        )
    
    def test_cliente_activo_puede_facturar(self):
        """Un cliente activo puede recibir facturas."""
        self.assertTrue(self.cliente_activo.puede_facturar())
    
    def test_cliente_inactivo_no_puede_facturar(self):
        """Un cliente inactivo NO puede recibir facturas."""
        self.assertFalse(self.cliente_inactivo.puede_facturar())
    
    def test_cliente_bloqueado_no_puede_facturar(self):
        """Un cliente bloqueado por mora NO puede recibir facturas."""
        self.assertFalse(self.cliente_bloqueado.puede_facturar())


class TestProducto(unittest.TestCase):
    """Tests para la entidad Producto."""
    
    def setUp(self):
        self.producto = Producto(
            id=1, codigo="PROD001", descripcion="Laptop Gamer",
            precio_unitario=2500.00, stock_disponible=10,
            tipo_impuesto_iva=0.19
        )
    
    def test_tiene_stock_suficiente(self):
        """Verificar stock cuando hay suficiente."""
        self.assertTrue(self.producto.tiene_stock(5))
    
    def test_no_tiene_stock_suficiente(self):
        """Verificar stock cuando NO hay suficiente."""
        self.assertFalse(self.producto.tiene_stock(15))
    
    def test_calcular_subtotal(self):
        """Calcular subtotal correctamente."""
        self.assertEqual(self.producto.calcular_subtotal(2), 5000.00)
    
    def test_calcular_impuesto(self):
        """Calcular impuesto correctamente (19%)."""
        self.assertEqual(self.producto.calcular_impuesto(2), 950.00)
    
    def test_calcular_total_linea(self):
        """Calcular total de línea (subtotal + impuesto)."""
        self.assertEqual(self.producto.calcular_total_linea(2), 5950.00)
    
    def test_descontar_stock(self):
        """Descontar stock correctamente."""
        self.producto.descontar_stock(3)
        self.assertEqual(self.producto.stock_disponible, 7)
    
    def test_descontar_stock_insuficiente(self):
        """Lanzar excepción cuando stock es insuficiente."""
        with self.assertRaises(ValueError):
            self.producto.descontar_stock(15)


class TestFactura(unittest.TestCase):
    """Tests para la entidad Factura."""
    
    def setUp(self):
        self.cliente = Cliente(
            id=1, nombre_razon_social="Empresa ABC",
            identificacion_nit="123456789",
            correo_electronico="contacto@abc.com",
            direccion="Calle 123", telefono="3001234567",
            estado=EstadoCliente.ACTIVO
        )
        self.producto1 = Producto(
            id=1, codigo="PROD001", descripcion="Laptop Gamer",
            precio_unitario=2500.00, stock_disponible=10,
            tipo_impuesto_iva=0.19
        )
        self.producto2 = Producto(
            id=2, codigo="PROD002", descripcion="Mouse Inalámbrico",
            precio_unitario=50.00, stock_disponible=20,
            tipo_impuesto_iva=0.19
        )
        self.factura = Factura(id=1, cliente=self.cliente)
    
    def test_agregar_linea_exitosa(self):
        """Agregar línea de producto exitosamente."""
        self.factura.agregar_linea(self.producto1, 2)
        self.assertEqual(len(self.factura.lineas), 1)
        self.assertEqual(self.factura.subtotal_general, 5000.00)
    
    def test_agregar_linea_stock_insuficiente(self):
        """No permitir agregar producto sin stock."""
        with self.assertRaises(ValueError):
            self.factura.agregar_linea(self.producto1, 15)
    
    def test_calcular_totales(self):
        """Calcular totales correctamente con múltiples líneas."""
        self.factura.agregar_linea(self.producto1, 1)  # $2500 + $475 = $2975
        self.factura.agregar_linea(self.producto2, 2)  # $100 + $19 = $119
        
        self.assertEqual(self.factura.subtotal_general, 2600.00)
        self.assertEqual(self.factura.impuestos_general, 494.00)
        self.assertEqual(self.factura.total_general, 3094.00)
    
    def test_anular_factura(self):
        """Anular una factura emitida."""
        self.factura.anular()
        self.assertEqual(self.factura.estado, EstadoFactura.ANULADA)
    
    def test_no_anular_factura_ya_anulada(self):
        """No permitir anular una factura ya anulada."""
        self.factura.anular()
        with self.assertRaises(ValueError):
            self.factura.anular()
    
    def test_no_agregar_linea_a_factura_anulada(self):
        """No permitir agregar productos a factura anulada."""
        self.factura.anular()
        with self.assertRaises(ValueError):
            self.factura.agregar_linea(self.producto1, 1)


if __name__ == "__main__":
    unittest.main()
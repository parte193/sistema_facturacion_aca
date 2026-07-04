"""
Capa de Aplicación - Servicios de Casos de Uso
Orquesta el flujo de trabajo y coordina la ejecución de los casos de uso
llamando a la lógica de negocio.
"""
from typing import List, Optional
from datetime import datetime

from src.negocio.cliente import Cliente, EstadoCliente
from src.negocio.producto import Producto
from src.negocio.factura import Factura, EstadoFactura
from src.negocio.exceptions import (
    ClienteNoActivoException,
    StockInsuficienteException,
    FacturaYaAnuladaException
)
from src.repositorio.interfaces import (
    IClienteRepositorio, IProductoRepositorio, IFacturaRepositorio
)


class FacturacionServicio:
    """
    Servicio de aplicación que coordina los casos de uso de facturación.
    Responsabilidades:
    1. Implementar caso de uso: crearFactura(clienteId, itemsList)
    2. Implementar caso de uso: anularFactura(facturaId)
    3. Coordinar la transacción (factura + actualización de inventario)
    """
    
    def __init__(self,
                 cliente_repo: IClienteRepositorio,
                 producto_repo: IProductoRepositorio,
                 factura_repo: IFacturaRepositorio):
        self.cliente_repo = cliente_repo
        self.producto_repo = producto_repo
        self.factura_repo = factura_repo
    
    # ──────────────────────────────────────────────────────────────
    # CASO DE USO 1: Crear Factura
    # ──────────────────────────────────────────────────────────────
    def crear_factura(self, cliente_id: int, items: List[dict]) -> Factura:
        """
        Caso de uso: Crear una nueva factura.
        
        Args:
            cliente_id: ID del cliente
            items: Lista de diccionarios con {'producto_id': int, 'cantidad': int}
        
        Returns:
            Factura creada y guardada
        
        Raises:
            ClienteNoActivoException: Si el cliente no está activo
            StockInsuficienteException: Si no hay stock suficiente
            ValueError: Si los datos son inválidos
        """
        # 1. Validar y obtener cliente
        cliente = self.cliente_repo.buscar_por_id(cliente_id)
        if not cliente:
            raise ValueError(f"Cliente con ID {cliente_id} no encontrado.")
        
        if not cliente.puede_facturar():
            raise ClienteNoActivoException(
                f"El cliente {cliente.nombre_razon_social} está en estado "
                f"'{cliente.estado.value}' y no puede recibir facturas."
            )
        
        # 2. Crear factura en memoria (capa de negocio)
        factura = Factura(id=0, cliente=cliente)
        
        # 3. Procesar cada línea de producto
        productos_actualizar = []
        for item in items:
            producto_id = item['producto_id']
            cantidad = item['cantidad']
            
            # Validar cantidad positiva
            if cantidad <= 0:
                raise ValueError(f"La cantidad debe ser positiva. Recibido: {cantidad}")
            
            # Obtener producto
            producto = self.producto_repo.buscar_por_id(producto_id)
            if not producto:
                raise ValueError(f"Producto con ID {producto_id} no encontrado.")
            
            # Validar stock (regla de negocio)
            if not producto.tiene_stock(cantidad):
                raise StockInsuficienteException(
                    f"Stock insuficiente para {producto.descripcion}. "
                    f"Disponible: {producto.stock_disponible}, Solicitado: {cantidad}"
                )
            
            # Agregar línea a la factura
            factura.agregar_linea(producto, cantidad)
            productos_actualizar.append((producto, cantidad))
        
        # 4. Coordinar transacción: Guardar factura + Actualizar stock
        # Si algo falla, se debe revertir (en producción usar transacciones DB)
        try:
            # Guardar factura en base de datos
            factura_guardada = self.factura_repo.guardar(factura)
            
            # Actualizar stock de productos
            for producto, cantidad in productos_actualizar:
                nuevo_stock = producto.stock_disponible - cantidad
                self.producto_repo.actualizar_stock(producto.id, nuevo_stock)
                producto.stock_disponible = nuevo_stock  # Actualizar en memoria
            
            return factura_guardada
            
        except Exception as e:
            # En un sistema real, aquí se haría rollback de la transacción
            raise RuntimeError(f"Error al guardar la factura: {str(e)}")
    
    # ──────────────────────────────────────────────────────────────
    # CASO DE USO 2: Anular Factura
    # ──────────────────────────────────────────────────────────────
    def anular_factura(self, factura_id: int) -> bool:
        """
        Caso de uso: Anular una factura existente.
        
        Args:
            factura_id: ID de la factura a anular
        
        Returns:
            True si se anuló correctamente
        
        Raises:
            FacturaYaAnuladaException: Si la factura ya está anulada
            ValueError: Si la factura no existe
        """
        factura = self.factura_repo.buscar_por_id(factura_id)
        if not factura:
            raise ValueError(f"Factura con ID {factura_id} no encontrada.")
        
        if factura.estado == EstadoFactura.ANULADA:
            raise FacturaYaAnuladaException(
                f"La factura #{factura_id} ya se encuentra anulada."
            )
        
        # Anular en base de datos
        resultado = self.factura_repo.anular(factura_id)
        
        # Restaurar stock de productos (compensación)
        for linea in factura.lineas:
            producto = linea.producto
            nuevo_stock = producto.stock_disponible + linea.cantidad
            self.producto_repo.actualizar_stock(producto.id, nuevo_stock)
        
        return resultado
    
    # ──────────────────────────────────────────────────────────────
    # CONSULTAS
    # ──────────────────────────────────────────────────────────────
    def consultar_historial_cliente(self, cliente_id: int) -> List[Factura]:
        """Consultar historial de facturación de un cliente específico."""
        return self.factura_repo.buscar_por_cliente(cliente_id)
    
    def consultar_por_rango_fecha(self, fecha_inicio: datetime, fecha_fin: datetime) -> List[Factura]:
        """Consultar facturas por rango de fechas."""
        return self.factura_repo.buscar_por_rango_fecha(fecha_inicio, fecha_fin)
    
    def obtener_factura(self, factura_id: int) -> Optional[Factura]:
        """Obtener una factura por su ID."""
        return self.factura_repo.buscar_por_id(factura_id)
"""
Capa de Negocio (Dominio) - Entidades Factura y LineaFactura
"""
from dataclasses import dataclass, field
from datetime import datetime
from typing import List
from enum import Enum

from .cliente import Cliente
from .producto import Producto


class EstadoFactura(Enum):
    EMITIDA = "emitida"
    ANULADA = "anulada"


@dataclass
class LineaFactura:
    """Línea individual de una factura."""
    producto: Producto
    cantidad: int
    subtotal: float = 0.0
    impuesto: float = 0.0
    total_linea: float = 0.0
    
    def __post_init__(self):
        self.subtotal = self.producto.calcular_subtotal(self.cantidad)
        self.impuesto = self.producto.calcular_impuesto(self.cantidad)
        self.total_linea = self.producto.calcular_total_linea(self.cantidad)
    
    def __str__(self):
        return f"Linea({self.producto.codigo} x{self.cantidad} = ${self.total_linea:.2f})"


@dataclass
class Factura:
    """
    Entidad Factura del dominio.
    Reglas de negocio:
    - No se puede facturar productos sin stock.
    - No se puede emitir factura a cliente inactivo/bloqueado.
    - Una factura ya anulada no puede modificarse ni anularse de nuevo.
    """
    id: int
    cliente: Cliente
    fecha_emision: datetime = field(default_factory=datetime.now)
    lineas: List[LineaFactura] = field(default_factory=list)
    subtotal_general: float = 0.0
    impuestos_general: float = 0.0
    total_general: float = 0.0
    estado: EstadoFactura = EstadoFactura.EMITIDA
    
    def agregar_linea(self, producto: Producto, cantidad: int) -> None:
        """Agregar una línea de producto a la factura."""
        if self.estado == EstadoFactura.ANULADA:
            raise ValueError("No se pueden agregar productos a una factura anulada.")
        
        if not producto.tiene_stock(cantidad):
            raise ValueError(f"Stock insuficiente para el producto {producto.codigo}. "
                           f"Disponible: {producto.stock_disponible}, Solicitado: {cantidad}")
        
        linea = LineaFactura(producto=producto, cantidad=cantidad)
        self.lineas.append(linea)
        self._recalcular_totales()
    
    def _recalcular_totales(self) -> None:
        """Recalcular los totales de la factura."""
        self.subtotal_general = sum(linea.subtotal for linea in self.lineas)
        self.impuestos_general = sum(linea.impuesto for linea in self.lineas)
        self.total_general = sum(linea.total_linea for linea in self.lineas)
    
    def anular(self) -> None:
        """Anular la factura. Regla: No se puede anular una factura ya anulada."""
        if self.estado == EstadoFactura.ANULADA:
            raise ValueError("La factura ya se encuentra anulada.")
        self.estado = EstadoFactura.ANULADA
    
    def puede_modificarse(self) -> bool:
        """Verificar si la factura puede modificarse."""
        return self.estado == EstadoFactura.EMITIDA
    
    def __str__(self):
        return f"Factura #{self.id} - Cliente: {self.cliente.nombre_razon_social} - Total: ${self.total_general:.2f} - Estado: {self.estado.value}"
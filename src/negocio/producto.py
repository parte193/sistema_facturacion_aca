"""
Capa de Negocio (Dominio) - Entidad Producto
"""
from dataclasses import dataclass
from typing import Optional


@dataclass
class Producto:
    """
    Entidad Producto del dominio.
    Reglas de negocio: No se puede facturar si no hay stock suficiente.
    """
    id: int
    codigo: str
    descripcion: str
    precio_unitario: float
    stock_disponible: int
    tipo_impuesto_iva: float  # Porcentaje de IVA (ej: 0.19 para 19%)
    
    def tiene_stock(self, cantidad: int) -> bool:
        """Regla de negocio: Verificar si hay stock suficiente."""
        return self.stock_disponible >= cantidad
    
    def calcular_subtotal(self, cantidad: int) -> float:
        """Calcular subtotal sin IVA."""
        return self.precio_unitario * cantidad
    
    def calcular_impuesto(self, cantidad: int) -> float:
        """Calcular valor del impuesto/IVA."""
        return self.calcular_subtotal(cantidad) * self.tipo_impuesto_iva
    
    def calcular_total_linea(self, cantidad: int) -> float:
        """Calcular total de la línea (subtotal + impuesto)."""
        return self.calcular_subtotal(cantidad) + self.calcular_impuesto(cantidad)
    
    def descontar_stock(self, cantidad: int) -> None:
        """Descontar stock después de una venta."""
        if not self.tiene_stock(cantidad):
            raise ValueError(f"Stock insuficiente. Disponible: {self.stock_disponible}, Solicitado: {cantidad}")
        self.stock_disponible -= cantidad
    
    def __str__(self):
        return f"Producto({self.codigo}: {self.descripcion}, Precio: ${self.precio_unitario:.2f}, Stock: {self.stock_disponible})"
"""
Excepciones personalizadas de la capa de negocio.
"""

class FacturacionException(Exception):
    """Excepción base para el dominio de facturación."""
    pass

class ClienteNoActivoException(FacturacionException):
    """El cliente no está en estado activo."""
    pass

class StockInsuficienteException(FacturacionException):
    """No hay stock suficiente para el producto."""
    pass

class FacturaYaAnuladaException(FacturacionException):
    """La factura ya fue anulada previamente."""
    pass

class FacturaNoModificableException(FacturacionException):
    """La factura no puede modificarse porque está anulada."""
    pass
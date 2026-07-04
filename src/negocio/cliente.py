"""
Capa de Negocio (Dominio) - Entidad Cliente
Contiene las entidades del sistema y las reglas del núcleo del negocio.
"""
from dataclasses import dataclass, field
from typing import Optional
from enum import Enum


class EstadoCliente(Enum):
    ACTIVO = "activo"
    INACTIVO = "inactivo"
    BLOQUEADO_MORA = "bloqueado_por_mora"


@dataclass
class Cliente:
    """
    Entidad Cliente del dominio.
    Reglas de negocio: Un cliente bloqueado o inactivo no puede recibir facturas.
    """
    id: int
    nombre_razon_social: str
    identificacion_nit: str
    correo_electronico: str
    direccion: str
    telefono: str
    estado: EstadoCliente = EstadoCliente.ACTIVO
    
    def puede_facturar(self) -> bool:
        """Regla de negocio: Validar si el cliente puede recibir facturas."""
        return self.estado == EstadoCliente.ACTIVO
    
    def __str__(self):
        return f"Cliente({self.nombre_razon_social}, NIT: {self.identificacion_nit}, Estado: {self.estado.value})"
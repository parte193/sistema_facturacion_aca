"""
Capa de Repositorio (Datos) - Interfaces (Contratos)
Define los contratos que cualquier implementación de repositorio debe cumplir.
Esto permite el desacoplamiento: podemos cambiar de SQLite a PostgreSQL
sin modificar las capas superiores.
"""
from abc import ABC, abstractmethod
from typing import List, Optional
from datetime import datetime

from src.negocio.cliente import Cliente, EstadoCliente
from src.negocio.producto import Producto
from src.negocio.factura import Factura


class IClienteRepositorio(ABC):
    """Interfaz para operaciones CRUD de Clientes."""
    
    @abstractmethod
    def guardar(self, cliente: Cliente) -> Cliente:
        """Guardar un nuevo cliente."""
        pass
    
    @abstractmethod
    def buscar_por_id(self, id: int) -> Optional[Cliente]:
        """Buscar cliente por ID."""
        pass
    
    @abstractmethod
    def buscar_por_nit(self, nit: str) -> Optional[Cliente]:
        """Buscar cliente por NIT."""
        pass
    
    @abstractmethod
    def listar_todos(self) -> List[Cliente]:
        """Listar todos los clientes."""
        pass
    
    @abstractmethod
    def actualizar(self, cliente: Cliente) -> Cliente:
        """Actualizar datos de un cliente."""
        pass


class IProductoRepositorio(ABC):
    """Interfaz para operaciones CRUD de Productos."""
    
    @abstractmethod
    def guardar(self, producto: Producto) -> Producto:
        """Guardar un nuevo producto."""
        pass
    
    @abstractmethod
    def buscar_por_id(self, id: int) -> Optional[Producto]:
        """Buscar producto por ID."""
        pass
    
    @abstractmethod
    def buscar_por_codigo(self, codigo: str) -> Optional[Producto]:
        """Buscar producto por código."""
        pass
    
    @abstractmethod
    def listar_todos(self) -> List[Producto]:
        """Listar todos los productos."""
        pass
    
    @abstractmethod
    def actualizar_stock(self, producto_id: int, nueva_cantidad: int) -> bool:
        """Actualizar stock de un producto."""
        pass


class IFacturaRepositorio(ABC):
    """Interfaz para operaciones CRUD de Facturas."""
    
    @abstractmethod
    def guardar(self, factura: Factura) -> Factura:
        """Guardar una nueva factura."""
        pass
    
    @abstractmethod
    def buscar_por_id(self, id: int) -> Optional[Factura]:
        """Buscar factura por ID."""
        pass
    
    @abstractmethod
    def buscar_por_cliente(self, cliente_id: int) -> List[Factura]:
        """Buscar facturas por cliente."""
        pass
    
    @abstractmethod
    def buscar_por_rango_fecha(self, fecha_inicio: datetime, fecha_fin: datetime) -> List[Factura]:
        """Buscar facturas por rango de fechas."""
        pass
    
    @abstractmethod
    def anular(self, factura_id: int) -> bool:
        """Anular una factura."""
        pass
    
    @abstractmethod
    def listar_todas(self) -> List[Factura]:
        """Listar todas las facturas."""
        pass
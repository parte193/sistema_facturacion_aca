"""
Configuración del Sistema de Facturación
Inyección de dependencias para conectar las capas.
"""
import os

from src.repositorio.sqlite_repositorio import (
    SQLiteRepositorio,
    ClienteRepositorioSQLite,
    ProductoRepositorioSQLite,
    FacturaRepositorioSQLite
)
from src.aplicacion.servicios import FacturacionServicio


def configurar_sistema(db_path: str | None = None) -> FacturacionServicio:
    """
    Configura e inyecta las dependencias entre capas.

    Args:
        db_path: Ruta al archivo de base de datos SQLite.
                 Si es None, se usa 'facturacion.db' en la carpeta del proyecto.

    Esta función demuestra el desacoplamiento:
    - La capa de aplicación solo conoce las INTERFACES (IClienteRepositorio, etc.)
    - La implementación concreta (SQLite) se inyecta aquí.
    - Si cambiamos a PostgreSQL, solo modificamos esta función.
    """
    # Si no se especifica ruta, usar la carpeta del proyecto
    if db_path is None:
        # Obtener la carpeta donde está este archivo (src/config/)
        config_dir = os.path.dirname(os.path.abspath(__file__))
        # Subir dos niveles: src/config/ -> src/ -> proyecto/
        project_dir = os.path.dirname(os.path.dirname(config_dir))
        db_path = os.path.join(project_dir, "facturacion.db")

    print(f"[CONFIG] Base de datos: {os.path.abspath(db_path)}")

    # Capa de Repositorio (Datos)
    db_manager = SQLiteRepositorio(db_path)
    cliente_repo = ClienteRepositorioSQLite(db_manager)
    producto_repo = ProductoRepositorioSQLite(db_manager)
    factura_repo = FacturaRepositorioSQLite(db_manager, cliente_repo, producto_repo)

    # Capa de Aplicación (Orquestación)
    # Solo recibe las interfaces, no sabe que es SQLite
    servicio = FacturacionServicio(
        cliente_repo=cliente_repo,
        producto_repo=producto_repo,
        factura_repo=factura_repo
    )

    return servicio
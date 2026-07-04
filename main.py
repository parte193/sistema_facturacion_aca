"""
Sistema de Facturación Comercial - Punto de Entrada
Arquitectura en Capas: Presentación -> Aplicación -> Negocio -> Repositorio

Ejecutar: python main.py
"""
import sys
import os

# Obtener la carpeta donde está main.py
PROJECT_DIR = os.path.dirname(os.path.abspath(__file__))

# Agregar el directorio src al path
sys.path.insert(0, os.path.join(PROJECT_DIR, 'src'))

from src.config.configuracion import configurar_sistema
from src.presentacion.consola import ConsolaFacturacion


def main():
    """Punto de entrada principal del sistema."""
    print("\n" + "="*60)
    print("  INICIANDO SISTEMA DE FACTURACIÓN COMERCIAL")
    print("  Arquitectura en Capas - Python")
    print("="*60)

    # Configurar el sistema (inyección de dependencias)
    # La ruta de la DB se resuelve automáticamente en configuracion.py
    servicio = configurar_sistema()

    # Iniciar interfaz de presentación
    consola = ConsolaFacturacion(servicio)
    consola.ejecutar()


if __name__ == "__main__":
    main()
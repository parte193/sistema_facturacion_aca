"""
Capa de Presentación - Interfaz de Consola (CLI)
Interactúa con el usuario final, captura solicitudes y muestra resultados.
Responsabilidades:
1. Recibir datos del formulario (o consola) para crear factura.
2. Realizar validaciones de formato básicas.
3. Mostrar mensajes de éxito o errores amigables.
"""
import re
import sys
from datetime import datetime
from typing import List, Optional

from src.negocio.cliente import Cliente, EstadoCliente
from src.negocio.producto import Producto
from src.negocio.factura import Factura
from src.negocio.exceptions import (
    FacturacionException,
    ClienteNoActivoException,
    StockInsuficienteException,
    FacturaYaAnuladaException
)
from src.aplicacion.servicios import FacturacionServicio


class ValidadorPresentacion:
    """Validaciones de formato básicas de la capa de presentación."""

    # Patrón regex para validación de email (RFC 5322 simplificado)
    EMAIL_PATTERN = re.compile(
        r"^(?!\.)(?!.*\.\.)[a-zA-Z0-9.!#$%&'*+/=?^_`{|}~-]+"
        r"@[a-zA-Z0-9-]+\.[a-zA-Z]{2,}$"
    )

    @staticmethod
    def validar_email(email: str) -> bool:
        """Validar formato de correo electrónico."""
        return bool(ValidadorPresentacion.EMAIL_PATTERN.match(email))

    @staticmethod
    def validar_cantidad_positiva(cantidad) -> bool:
        """Validar que la cantidad sea un número entero positivo."""
        try:
            return int(cantidad) > 0
        except (ValueError, TypeError):
            return False

    @staticmethod
    def validar_campos_obligatorios(datos: dict, campos: List[str]) -> List[str]:
        """Verificar que los campos obligatorios no estén vacíos."""
        faltantes = []
        for campo in campos:
            if not datos.get(campo) or str(datos[campo]).strip() == "":
                faltantes.append(campo)
        return faltantes


class ConsolaFacturacion:
    """
    Interfaz de consola para el sistema de facturación.
    Simula una interfaz gráfica mediante menús en consola.
    """

    def __init__(self, servicio: FacturacionServicio):
        self.servicio = servicio
        self.validador = ValidadorPresentacion()

    def mostrar_menu(self):
        """Mostrar menú principal."""
        print("\n" + "="*50)
        print("   SISTEMA DE FACTURACIÓN COMERCIAL")
        print("="*50)
        print("1. Registrar Cliente")
        print("2. Registrar Producto")
        print("3. Crear Factura")
        print("4. Anular Factura")
        print("5. Consultar Historial por Cliente")
        print("6. Consultar por Rango de Fechas")
        print("7. Listar Clientes")
        print("8. Listar Productos")
        print("9. Listar Facturas")
        print("0. Salir")
        print("="*50)

    def ejecutar(self):
        """Bucle principal de la aplicación."""
        while True:
            self.mostrar_menu()
            opcion = input("Seleccione una opción: ").strip()

            try:
                if opcion == "1":
                    self.registrar_cliente()
                elif opcion == "2":
                    self.registrar_producto()
                elif opcion == "3":
                    self.crear_factura()
                elif opcion == "4":
                    self.anular_factura()
                elif opcion == "5":
                    self.consultar_historial_cliente()
                elif opcion == "6":
                    self.consultar_por_fechas()
                elif opcion == "7":
                    self.listar_clientes()
                elif opcion == "8":
                    self.listar_productos()
                elif opcion == "9":
                    self.listar_facturas()
                elif opcion == "0":
                    print("\n👋 ¡Gracias por usar el Sistema de Facturación!")
                    break
                else:
                    self.mostrar_error("Opción no válida. Intente nuevamente.")
            except Exception as e:
                self.mostrar_error(f"Error inesperado: {str(e)}")

    # ──────────────────────────────────────────────────────────────
    # RESPONSABILIDAD 1: Recibir datos del formulario
    # ──────────────────────────────────────────────────────────────
    def registrar_cliente(self):
        """Formulario para registrar un nuevo cliente."""
        print("\n--- REGISTRAR CLIENTE ---")

        datos = {
            "nombre_razon_social": input("Nombre / Razón Social: ").strip(),
            "identificacion_nit": input("Identificación / NIT: ").strip(),
            "correo_electronico": input("Correo Electrónico: ").strip(),
            "direccion": input("Dirección: ").strip(),
            "telefono": input("Teléfono: ").strip(),
        }

        # RESPONSABILIDAD 2: Validaciones de formato básicas
        campos_obligatorios = ["nombre_razon_social", "identificacion_nit", 
                               "correo_electronico", "direccion", "telefono"]
        faltantes = self.validador.validar_campos_obligatorios(datos, campos_obligatorios)

        if faltantes:
            self.mostrar_error(f"Campos obligatorios faltantes: {', '.join(faltantes)}")
            return

        # Validar formato de email
        if not self.validador.validar_email(datos["correo_electronico"]):
            self.mostrar_error("El correo electrónico no tiene un formato válido.")
            return

        # Crear y guardar cliente
        cliente = Cliente(
            id=0,
            nombre_razon_social=datos["nombre_razon_social"],
            identificacion_nit=datos["identificacion_nit"],
            correo_electronico=datos["correo_electronico"],
            direccion=datos["direccion"],
            telefono=datos["telefono"],
            estado=EstadoCliente.ACTIVO
        )

        cliente_guardado = self.servicio.cliente_repo.guardar(cliente)

        # RESPONSABILIDAD 3: Mostrar mensaje de éxito
        self.mostrar_exito(f"Cliente registrado exitosamente con ID: {cliente_guardado.id}")

    def registrar_producto(self):
        """Formulario para registrar un nuevo producto."""
        print("\n--- REGISTRAR PRODUCTO ---")

        try:
            datos = {
                "codigo": input("Código del Producto: ").strip(),
                "descripcion": input("Descripción: ").strip(),
                "precio_unitario": input("Precio Unitario: ").strip(),
                "stock_disponible": input("Stock Disponible: ").strip(),
                "tipo_impuesto_iva": input("Tipo de Impuesto/IVA (ej: 0.19 para 19%): ").strip(),
            }

            campos_obligatorios = ["codigo", "descripcion", "precio_unitario", 
                                   "stock_disponible", "tipo_impuesto_iva"]
            faltantes = self.validador.validar_campos_obligatorios(datos, campos_obligatorios)

            if faltantes:
                self.mostrar_error(f"Campos obligatorios faltantes: {', '.join(faltantes)}")
                return

            # Validar que precio y stock sean números positivos
            precio = float(datos["precio_unitario"])
            stock = int(datos["stock_disponible"])
            iva = float(datos["tipo_impuesto_iva"])

            if precio <= 0 or stock < 0 or iva < 0:
                self.mostrar_error("Los valores numéricos deben ser positivos.")
                return

            producto = Producto(
                id=0,
                codigo=datos["codigo"],
                descripcion=datos["descripcion"],
                precio_unitario=precio,
                stock_disponible=stock,
                tipo_impuesto_iva=iva
            )

            producto_guardado = self.servicio.producto_repo.guardar(producto)
            self.mostrar_exito(f"Producto registrado exitosamente con ID: {producto_guardado.id}")

        except ValueError:
            self.mostrar_error("Los campos numéricos deben contener valores válidos.")

    def crear_factura(self):
        """Formulario para crear una nueva factura."""
        print("\n--- CREAR FACTURA ---")

        try:
            cliente_id = int(input("ID del Cliente: ").strip())

            items = []
            while True:
                print("\n--- Agregar Producto a la Factura ---")
                producto_id = input("ID del Producto (o 'fin' para terminar): ").strip()

                if producto_id.lower() == 'fin':
                    break

                try:
                    producto_id = int(producto_id)
                    cantidad = input("Cantidad: ").strip()

                    if not self.validador.validar_cantidad_positiva(cantidad):
                        self.mostrar_error("La cantidad debe ser un número entero positivo.")
                        continue

                    items.append({"producto_id": producto_id, "cantidad": int(cantidad)})
                    print(f"✓ Producto {producto_id} agregado (cantidad: {cantidad})")

                except ValueError:
                    self.mostrar_error("ID de producto inválido.")

            if not items:
                self.mostrar_error("Debe agregar al menos un producto a la factura.")
                return

            # Llamar al caso de uso de la capa de aplicación
            factura = self.servicio.crear_factura(cliente_id, items)

            # Mostrar resumen de la factura
            self.mostrar_exito("\n" + "="*40)
            self.mostrar_exito("   FACTURA GENERADA CON ÉXITO")
            self.mostrar_exito("="*40)
            self.mostrar_factura(factura)

        except FacturacionException as e:
            self.mostrar_error(str(e))
        except ValueError as e:
            self.mostrar_error(f"Error de formato: {str(e)}")

    def anular_factura(self):
        """Formulario para anular una factura."""
        print("\n--- ANULAR FACTURA ---")

        try:
            factura_id = int(input("ID de la Factura a anular: ").strip())
            confirmacion = input("¿Está seguro de anular esta factura? (s/n): ").strip().lower()

            if confirmacion != 's':
                print("Operación cancelada.")
                return

            self.servicio.anular_factura(factura_id)
            self.mostrar_exito(f"Factura #{factura_id} anulada exitosamente.")

        except FacturacionException as e:
            self.mostrar_error(str(e))
        except ValueError:
            self.mostrar_error("ID de factura inválido.")

    def consultar_historial_cliente(self):
        """Consultar historial de facturación por cliente."""
        print("\n--- HISTORIAL DE FACTURACIÓN POR CLIENTE ---")

        try:
            cliente_id = int(input("ID del Cliente: ").strip())
            facturas = self.servicio.consultar_historial_cliente(cliente_id)

            if not facturas:
                print("No se encontraron facturas para este cliente.")
                return

            print(f"\n📋 Historial de facturación (Cliente ID: {cliente_id})")
            print("-" * 60)
            for factura in facturas:
                self.mostrar_factura_resumen(factura)

        except ValueError:
            self.mostrar_error("ID de cliente inválido.")

    def consultar_por_fechas(self):
        """Consultar facturas por rango de fechas."""
        print("\n--- CONSULTAR POR RANGO DE FECHAS ---")

        try:
            fecha_inicio_str = input("Fecha Inicio (YYYY-MM-DD): ").strip()
            fecha_fin_str = input("Fecha Fin (YYYY-MM-DD): ").strip()

            fecha_inicio = datetime.strptime(fecha_inicio_str, "%Y-%m-%d")
            fecha_fin = datetime.strptime(fecha_fin_str, "%Y-%m-%d")

            if fecha_inicio > fecha_fin:
                self.mostrar_error("La fecha de inicio no puede ser posterior a la fecha fin.")
                return

            facturas = self.servicio.consultar_por_rango_fecha(fecha_inicio, fecha_fin)

            if not facturas:
                print("No se encontraron facturas en el rango especificado.")
                return

            print(f"\n📋 Facturas del {fecha_inicio_str} al {fecha_fin_str}")
            print("-" * 60)
            for factura in facturas:
                self.mostrar_factura_resumen(factura)

        except ValueError:
            self.mostrar_error("Formato de fecha inválido. Use YYYY-MM-DD.")

    def listar_clientes(self):
        """Listar todos los clientes registrados."""
        print("\n--- LISTA DE CLIENTES ---")
        clientes = self.servicio.cliente_repo.listar_todos()

        if not clientes:
            print("No hay clientes registrados.")
            return

        print(f"{'ID':<5} {'Nombre/Razón Social':<25} {'NIT':<15} {'Estado':<15}")
        print("-" * 65)
        for c in clientes:
            print(f"{c.id:<5} {c.nombre_razon_social:<25} {c.identificacion_nit:<15} {c.estado.value:<15}")

    def listar_productos(self):
        """Listar todos los productos registrados."""
        print("\n--- LISTA DE PRODUCTOS ---")
        productos = self.servicio.producto_repo.listar_todos()

        if not productos:
            print("No hay productos registrados.")
            return

        print(f"{'ID':<5} {'Código':<12} {'Descripción':<25} {'Precio':<12} {'Stock':<8} {'IVA':<8}")
        print("-" * 75)
        for p in productos:
            print(f"{p.id:<5} {p.codigo:<12} {p.descripcion:<25} ${p.precio_unitario:<11.2f} {p.stock_disponible:<8} {p.tipo_impuesto_iva*100:.0f}%")

    def listar_facturas(self):
        """Listar todas las facturas."""
        print("\n--- LISTA DE FACTURAS ---")
        facturas = self.servicio.factura_repo.listar_todas()

        if not facturas:
            print("No hay facturas registradas.")
            return

        print(f"{'ID':<5} {'Cliente':<25} {'Fecha':<20} {'Total':<12} {'Estado':<10}")
        print("-" * 75)
        for f in facturas:
            print(f"{f.id:<5} {f.cliente.nombre_razon_social:<25} {f.fecha_emision.strftime('%Y-%m-%d %H:%M'):<20} ${f.total_general:<11.2f} {f.estado.value:<10}")

    # ──────────────────────────────────────────────────────────────
    # RESPONSABILIDAD 3: Mostrar mensajes amigables
    # ──────────────────────────────────────────────────────────────
    def mostrar_exito(self, mensaje: str):
        """Mostrar mensaje de éxito."""
        print(f"✅ {mensaje}")

    def mostrar_error(self, mensaje: str):
        """Mostrar mensaje de error amigable."""
        print(f"❌ ERROR: {mensaje}")

    def mostrar_factura(self, factura: Factura):
        """Mostrar detalle completo de una factura."""
        print(f"\n📄 FACTURA #{factura.id}")
        print(f"   Cliente: {factura.cliente.nombre_razon_social}")
        print(f"   NIT: {factura.cliente.identificacion_nit}")
        print(f"   Fecha: {factura.fecha_emision.strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"   Estado: {factura.estado.value.upper()}")
        print("-" * 45)
        print(f"{'Producto':<25} {'Cant.':<8} {'Subtotal':<12} {'IVA':<10} {'Total':<12}")
        print("-" * 70)
        for linea in factura.lineas:
            print(f"{linea.producto.descripcion:<25} {linea.cantidad:<8} "
                  f"${linea.subtotal:<11.2f} ${linea.impuesto:<9.2f} ${linea.total_linea:<11.2f}")
        print("-" * 70)
        print(f"{'SUBTOTAL:':<50} ${factura.subtotal_general:.2f}")
        print(f"{'IMPUESTOS:':<50} ${factura.impuestos_general:.2f}")
        print(f"{'TOTAL GENERAL:':<50} ${factura.total_general:.2f}")
        print("=" * 70)

    def mostrar_factura_resumen(self, factura: Factura):
        """Mostrar resumen de una factura."""
        estado_icon = "🟢" if factura.estado.value == "emitida" else "🔴"
        print(f"{estado_icon} Factura #{factura.id} | {factura.fecha_emision.strftime('%Y-%m-%d')} | "
              f"Cliente: {factura.cliente.nombre_razon_social} | "
              f"Total: ${factura.total_general:.2f} | Estado: {factura.estado.value}")
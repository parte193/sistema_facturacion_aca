# Sistema de Facturación - Arquitectura en Capas

<p align="center">
  <strong>Sistema de Facturación desarrollado en Python utilizando el patrón de Arquitectura en Capas.</strong>
</p>

---

## 📖 Descripción

Este proyecto consiste en un sistema de facturación desarrollado como evidencia académica para la asignatura **Arquitectura de Software**.

La aplicación implementa el patrón **Arquitectura en Capas (Layered Architecture)**, separando las responsabilidades del sistema en cuatro niveles principales:

<ul>
    <li><strong>Presentación:</strong> Interfaz de consola (CLI) para la interacción con el usuario.</li>
    <li><strong>Aplicación:</strong> Coordina los casos de uso y el flujo de ejecución.</li>
    <li><strong>Negocio (Dominio):</strong> Contiene las reglas de negocio y entidades principales.</li>
    <li><strong>Repositorio (Datos):</strong> Gestiona la persistencia utilizando SQLite.</li>
</ul>

Esta arquitectura facilita el mantenimiento, la reutilización del código y la escalabilidad del sistema.

---

## 🚀 Funcionalidades

<ul>
    <li>Registro de clientes.</li>
    <li>Registro de productos.</li>
    <li>Generación de facturas.</li>
    <li>Cálculo automático de subtotal, IVA y total.</li>
    <li>Consulta del historial de facturación.</li>
    <li>Anulación de facturas.</li>
    <li>Actualización automática del inventario.</li>
    <li>Persistencia de información mediante SQLite.</li>
</ul>

---

## 🛠 Tecnologías utilizadas

<ul>
    <li>Python 3</li>
    <li>SQLite</li>
    <li>Programación Orientada a Objetos</li>
    <li>Arquitectura en Capas</li>
</ul>

---

## 📂 Estructura del proyecto

<pre>
SistemaFacturacion/
│
├── presentacion/
├── aplicacion/
├── dominio/
├── repositorio/
├── database/
├── tests/
├── main.py
└── README.md
</pre>

---

## ▶️ Cómo ejecutar el proyecto

### 1. Clonar el repositorio

```bash
git clone https://github.com/parte193/sistema_facturacion_aca.git
```

### 2. Ingresar a la carpeta del proyecto

```bash
cd sistema_facturacion_aca
```

### 3. Verificar que Python esté instalado

```bash
python --version
```

o

```bash
python3 --version
```

Debe mostrar una versión de Python 3.x.

### 4. Instalar dependencias (si existen)

Si el proyecto incluye un archivo **requirements.txt**, ejecutar:

```bash
pip install -r requirements.txt
```

En caso contrario, no es necesario instalar librerías adicionales, ya que el proyecto utiliza principalmente módulos estándar de Python.

### 5. Ejecutar la aplicación

En Windows:

```bash
python main.py
```

En Linux o macOS:

```bash
python3 main.py
```

---

## 💻 Uso del sistema

Una vez iniciado el programa, se mostrará un menú en consola desde el cual el usuario podrá:

<ul>
    <li>Registrar clientes.</li>
    <li>Registrar productos.</li>
    <li>Crear facturas.</li>
    <li>Consultar facturas.</li>
    <li>Anular facturas.</li>
    <li>Salir del sistema.</li>
</ul>

Toda la información será almacenada automáticamente en la base de datos SQLite.

---

## 🏛 Arquitectura

<pre>
Presentación
      │
      ▼
Aplicación
      │
      ▼
Negocio (Dominio)
      │
      ▼
Repositorio
      │
      ▼
SQLite
</pre>

Cada capa tiene una responsabilidad específica y únicamente se comunica con la capa inmediatamente inferior, favoreciendo el desacoplamiento y el mantenimiento del software.

---
Proyecto desarrollado para la asignatura **Arquitectura de Software**.

---
## Test unitarios

<ul>
    <li>python -m unittest tests.test_negocio -v    | 16 tests unitarios</li><br/>
    <li>python -m unittest tests.test_aplicacion -v | 6 tests de integración</li>
</ul>

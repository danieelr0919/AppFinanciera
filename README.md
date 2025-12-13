# 💰 App Financiera

Aplicación de gestión financiera personal desarrollada con Python y Flet. Permite gestionar ingresos, gastos, categorías, presupuestos y alertas de manera intuitiva.

## 📋 Características

- **Dashboard**: Visualización de resumen financiero con gráficos de ingresos y gastos
- **Transacciones**: Registro y gestión de ingresos y gastos
- **Categorías**: Organización de transacciones por categorías personalizadas
- **Presupuestos**: Control de límites de gasto por categoría y mes
- **Alertas**: Notificaciones automáticas cuando se alcanza o supera un presupuesto
- **Tema claro/oscuro**: Interfaz adaptable con cambio de tema

## 🔧 Requisitos Previos

Antes de instalar la aplicación, asegúrate de tener instalado:

1. **Python 3.8 o superior**
   - Descarga desde [python.org](https://www.python.org/downloads/)
   - Durante la instalación, marca la opción "Add Python to PATH"

2. **MySQL Server**
   - Descarga desde [mysql.com](https://dev.mysql.com/downloads/mysql/)
   - O instala XAMPP que incluye MySQL: [xampp.org](https://www.apachefriends.org/)

3. **Git** (opcional, para clonar el repositorio)
   - Descarga desde [git-scm.com](https://git-scm.com/downloads)

## 📦 Instalación

### Paso 1: Clonar o descargar el proyecto

Si tienes Git instalado:
```bash
git clone <url-del-repositorio>
cd AppFinanciera
```

O descarga el proyecto como ZIP y extrae los archivos.

### Paso 2: Crear un entorno virtual (recomendado)

Abre una terminal en la carpeta del proyecto y ejecuta:

**Windows:**
```bash
python -m venv venv
venv\Scripts\activate
```

**Linux/Mac:**
```bash
python3 -m venv venv
source venv/bin/activate
```

### Paso 3: Instalar dependencias

Con el entorno virtual activado, instala las dependencias necesarias:

```bash
pip install flet mysql-connector-python
```

O crea un archivo `requirements.txt` con el siguiente contenido:
```
flet
mysql-connector-python
```

Y luego instala con:
```bash
pip install -r requirements.txt
```

### Paso 4: Configurar la base de datos

1. **Iniciar MySQL Server**
   - Si usas XAMPP, inicia el servicio MySQL desde el panel de control
   - Si instalaste MySQL directamente, asegúrate de que el servicio esté corriendo

2. **Crear la base de datos**

   Abre MySQL Workbench, phpMyAdmin o la línea de comandos de MySQL y ejecuta:

   ```sql
   CREATE DATABASE finanzas_app;
   ```

3. **Crear las tablas**

   Ejecuta el siguiente script SQL en la base de datos `finanzas_app`:

   ```sql
   USE finanzas_app;

   CREATE TABLE categorias (
       id INT AUTO_INCREMENT PRIMARY KEY,
       nombre VARCHAR(100) NOT NULL,
       tipo ENUM('ingreso', 'gasto') NOT NULL
   );

   CREATE TABLE transacciones (
       id INT AUTO_INCREMENT PRIMARY KEY,
       tipo ENUM('ingreso', 'gasto') NOT NULL,
       monto DECIMAL(10, 2) NOT NULL,
       fecha DATE NOT NULL,
       descripcion TEXT,
       fuente VARCHAR(100),
       categoria_id INT,
       FOREIGN KEY (categoria_id) REFERENCES categorias(id) ON DELETE SET NULL
   );

   CREATE TABLE presupuestos (
       id INT AUTO_INCREMENT PRIMARY KEY,
       categoria_id INT NOT NULL,
       limite DECIMAL(10, 2) NOT NULL,
       mes_año DATE NOT NULL,
       FOREIGN KEY (categoria_id) REFERENCES categorias(id) ON DELETE CASCADE
   );

   CREATE TABLE alertas (
       id INT AUTO_INCREMENT PRIMARY KEY,
       categoria_id INT NOT NULL,
       presupuesto_id INT NOT NULL,
       tipo ENUM('advertencia', 'exceso') NOT NULL,
       mensaje TEXT NOT NULL,
       vista BOOLEAN DEFAULT FALSE,
       fecha TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
       FOREIGN KEY (categoria_id) REFERENCES categorias(id) ON DELETE CASCADE,
       FOREIGN KEY (presupuesto_id) REFERENCES presupuestos(id) ON DELETE CASCADE
   );
   ```

4. **Configurar credenciales de MySQL**

   Abre el archivo `database.py` y ajusta las credenciales de conexión según tu configuración:

   ```python
   self.connection = mysql.connector.connect(
       host="localhost",
       database="finanzas_app",
       user="root",          # Cambia si usas otro usuario
       password=''           # Agrega tu contraseña si es necesario
   )
   ```

## 🚀 Uso

### Ejecutar la aplicación

Con el entorno virtual activado, ejecuta:

```bash
python main.py
```

O si usas Python 3 específicamente:

```bash
python3 main.py
```

La aplicación se abrirá en una ventana nueva con la interfaz gráfica.

### Navegación

- **Dashboard**: Vista general con resumen financiero y gráficos
- **Transacciones**: Agregar, editar y eliminar ingresos y gastos
- **Categorías**: Gestionar categorías de ingresos y gastos
- **Presupuestos**: Establecer límites de gasto por categoría y mes
- **Alertas**: Ver notificaciones sobre presupuestos alcanzados o superados

### Funcionalidades principales

1. **Registrar transacciones**: 
   - Selecciona el tipo (ingreso/gasto)
   - Ingresa monto, fecha, descripción y fuente
   - Asigna una categoría

2. **Gestionar categorías**:
   - Crea categorías personalizadas para organizar tus finanzas
   - Edita o elimina categorías existentes

3. **Configurar presupuestos**:
   - Establece límites mensuales por categoría
   - La aplicación generará alertas automáticamente

4. **Monitorear alertas**:
   - Recibe notificaciones cuando alcances el 80% del presupuesto
   - Alerta cuando superes el límite establecido

## 📁 Estructura del Proyecto

```
AppFinanciera/
│
├── main.py                 # Punto de entrada de la aplicación
├── database.py             # Clase para gestión de base de datos
├── validators.py           # Validaciones de datos
├── reports.py              # Generación de reportes
│
├── models/                 # Modelos de datos
│   ├── __init__.py
│   ├── transaccion_model.py
│   ├── categoria_model.py
│   ├── presupuesto_model.py
│   └── alerta_model.py
│
└── ui/                     # Interfaz de usuario
    ├── __init__.py
    ├── components.py       # Componentes reutilizables
    └── screens.py          # Pantallas de la aplicación
```

## ⚙️ Configuración Avanzada

### Cambiar el puerto de MySQL

Si MySQL no está en el puerto por defecto (3306), modifica `database.py`:

```python
self.connection = mysql.connector.connect(
    host="localhost",
    port=3307,  # Cambia el puerto aquí
    database="finanzas_app",
    user="root",
    password=''
)
```

### Cambiar el tamaño mínimo de la ventana

Edita `main.py` y modifica:

```python
page.window_min_width = 900   # Ancho mínimo
page.window_min_height = 600  # Alto mínimo
```

## 🐛 Solución de Problemas

### Error: "No module named 'flet'"
- Asegúrate de haber activado el entorno virtual
- Verifica que instalaste las dependencias: `pip install flet mysql-connector-python`

### Error: "Can't connect to MySQL server"
- Verifica que MySQL Server esté corriendo
- Comprueba las credenciales en `database.py`
- Asegúrate de que la base de datos `finanzas_app` existe

### Error: "Table doesn't exist"
- Ejecuta el script SQL para crear las tablas (ver Paso 4 de Instalación)

### La aplicación no se abre
- Verifica que Python 3.8+ esté instalado: `python --version`
- Revisa la consola para mensajes de error

## 📝 Notas

- La aplicación guarda todos los datos en MySQL local
- Se recomienda hacer respaldos periódicos de la base de datos
- Las alertas se generan automáticamente al registrar o editar gastos

## 📄 Licencia

Este proyecto es de código abierto y está disponible para uso personal y educativo.

## 👤 Autor

Desarrollado para gestión financiera personal.

---

**¡Disfruta gestionando tus finanzas! 💰**


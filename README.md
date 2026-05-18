# ETL Interactivo – Proyecto BD II

Herramienta de línea de comandos (terminal) para realizar procesos **ETL (Extract, Transform, Load)** desde una base de datos OLTP (**AdventureWorks2022**) hacia un Data Warehouse (**DW_AdventureWorks**), con soporte para transformaciones de datos y carga incremental.

---

## Descripción general

El sistema permite al usuario, a través de menús interactivos en consola:

1. **Extraer** datos de una tabla específica o mediante una consulta SQL personalizada desde el servidor OLTP.
2. **Transformar** los datos aplicando una o más operaciones disponibles.
3. **Cargar** los datos transformados al Data Warehouse de forma incremental (evitando duplicados).

---

## Estructura del proyecto

```
Proyecto_BDII_TERMINAL/
│
├── main.py                          # Punto de entrada de la aplicación
├── requirements.txt                 # Dependencias Python
│
├── BD_CONEXION/
│   ├── .env                         # Variables de entorno (configuración de conexiones)
│   ├── conexion_oltp.py             # Módulo de conexión a la BD OLTP
│   └── conexion_dw.py               # Módulo de conexión al Data Warehouse
│
├── ETL/
│   ├── incremental.py               # Lógica de carga incremental al DW
│   └── Transformaciones/
│       ├── concat.py                # Transformación: concatenar columnas
│       ├── extract_ymdh.py          # Transformación: extraer componentes de fecha
│       ├── to_lower.py              # Transformación: convertir texto a minúsculas
│       └── to_upper.py              # Transformación: convertir texto a mayúsculas
│
├── utils/
│   └── menus.py                     # Menús interactivos y utilidades de consola
│
├── DW_AdventureWorks.sql            # Script de creación del Data Warehouse
└── Consultas.sql                    # Consultas SQL de referencia para poblar el DW
```

---

## Requisitos previos

- **Python 3.8+**
- **SQL Server** con ODBC Driver 17 instalado
- Bases de datos disponibles:
  - `AdventureWorks2022` (fuente OLTP)
  - `DW_AdventureWorks` (destino, creada con `DW_AdventureWorks.sql`)

### Instalación de dependencias

```bash
pip install -r requirements.txt
```

Dependencias incluidas:

| Paquete | Versión mínima | Uso |
|---|---|---|
| `pandas` | 1.3.0 | Manipulación de datos |
| `pyodbc` | 4.0.0 | Conexión a SQL Server |
| `python-dotenv` | 0.19.0 | Variables de entorno |

---

## Configuración

Edita el archivo `BD_CONEXION/.env` con los datos de tu servidor:

```env
# Conexión OLTP (fuente)
DB_OLTP_SERVER=TU_SERVIDOR\SQLEXPRESS
DB_OLTP_NAME=AdventureWorks2022
DB_OLTP_AUTH=windows          # "windows" para autenticación integrada, otro valor para SQL auth
DB_OLTP_USER=                 # Solo si DB_OLTP_AUTH != windows
DB_OLTP_PASSWORD=             # Solo si DB_OLTP_AUTH != windows

# Conexión DW (destino)
DB_DW_SERVER=TU_SERVIDOR\SQLEXPRESS
DB_DW_NAME=DW_AdventureWorks
DB_DW_AUTH=windows
DB_DW_USER=
DB_DW_PASSWORD=
```

### Crear el Data Warehouse

Antes de usar el sistema, ejecuta el script de creación del DW en SQL Server:

```sql
-- Ejecutar en SQL Server Management Studio o Azure Data Studio
-- Archivo: DW_AdventureWorks.sql
```

El script crea las siguientes tablas:

| Tabla | Descripción |
|---|---|
| `Categories` | Categorías de productos |
| `CountryRegions` | Países y regiones |
| `Products` | Dimensión de productos |
| `Employees` | Dimensión de empleados |
| `Customers` | Dimensión de clientes |
| `Territories` | Dimensión de territorios de venta |
| `Dates` | Dimensión de fechas |
| `OrderTypes` | Tipos de orden (en tienda / en línea) |
| `FactSales` | Tabla de hechos de ventas |

---

## Uso

Ejecuta la aplicación desde la raíz del proyecto:

```bash
python main.py
```

### Flujo principal

```
MENÚ PRINCIPAL
  1. Extraer datos de tabla específica
  2. Extraer datos con consulta SQL personalizada
  3. Salir
```

#### Opción 1 – Tabla específica
1. Se listan las tablas disponibles del OLTP.
2. El usuario selecciona la tabla y las columnas a extraer.
3. Se muestra una vista previa de los datos.
4. Opcionalmente se aplican transformaciones.
5. Opcionalmente se cargan los datos al DW con mapeo de columnas.

#### Opción 2 – Consulta SQL personalizada
1. El usuario ingresa una consulta SQL directamente.
2. Se ejecuta contra el OLTP y se muestra vista previa.
3. Mismo flujo de transformaciones y carga que la opción anterior.

---

## Transformaciones disponibles

### `TO_LOWER`
Convierte columnas de texto a minúsculas. Se puede aplicar a columnas específicas o a todas las de tipo texto.

### `TO_UPPER`
Convierte columnas de texto a mayúsculas. Mismo comportamiento que `TO_LOWER`.

### `CONCAT`
Concatena dos o más columnas en una nueva columna. Parámetros configurables:
- Columnas a concatenar (se eliminan las originales)
- Separador (default: espacio)
- Nombre de la nueva columna (default: `concatenado`)

### `EXTRACT_YMDH`
Extrae componentes de una columna de tipo fecha. Componentes disponibles:
- Año (`year`)
- Mes (`month`)
- Día (`day`)
- Hora (`hour`)

Se pueden extraer uno, varios o todos los componentes.

---

## Carga incremental

La carga al DW es **incremental**: el sistema compara los registros del DataFrame con los ya existentes en la tabla destino usando la primera columna mapeada como clave. Solo se insertan los registros nuevos; los duplicados son omitidos e informados al usuario.

El proceso muestra un resumen antes de confirmar:
```
ANÁLISIS DE CARGA:
   Registros existentes en BD: 500
   Registros en archivo: 120
   Registros nuevos a insertar: 45
   Registros duplicados (no se insertarán): 75
```

---

## Consultas de referencia

El archivo `Consultas.sql` contiene las consultas SQL listas para extraer y poblar cada tabla del DW desde AdventureWorks2022:

- Clientes (`Customers`)
- Territorios (`Territories`)
- Empleados (`Employees`)
- Productos (`Products`)
- Fechas (`Dates`)
- Tipos de orden (`OrderTypes`)
- Tabla de hechos de ventas (`FactSales`)

---

## Notas

- El archivo `.env` contiene credenciales sensibles. **No subir al repositorio** en proyectos reales (agregar al `.gitignore`).
- La autenticación por defecto es **Windows (Trusted Connection)**. Para SQL Server Auth, cambiar `DB_*_AUTH` a cualquier otro valor y completar usuario y contraseña.
- Los archivos `__pycache__` y `.pyc` son generados automáticamente por Python y no deben modificarse manualmente.

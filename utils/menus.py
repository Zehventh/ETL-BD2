import pandas as pd
from BD_CONEXION.conexion_oltp import server_oltp_con
from BD_CONEXION.conexion_dw import server_dw_con

class MenuInteractivo:
    
    @staticmethod
    def clear_screen():
        """Limpia la pantalla"""
        import os
        os.system('cls' if os.name == 'nt' else 'clear')
    
    @staticmethod
    def print_header(title):
        """Imprime un encabezado bonito"""
        print("\n" + "="*60)
        print(f"  {title}")
        print("="*60 + "\n")
    
    @staticmethod
    def print_menu(options):
        """Imprime un menú con opciones numeradas"""
        for i, option in enumerate(options, 1):
            print(f"  {i}. {option}")
        print()
    
    @staticmethod
    def get_input(prompt, input_type=str, min_val=None, max_val=None):
        """
        Obtiene entrada del usuario con validación
        
        Args:
            prompt (str): Mensaje a mostrar
            input_type (type): Tipo de dato esperado
            min_val (int): Valor mínimo (para opciones numeradas)
            max_val (int): Valor máximo (para opciones numeradas)
        """
        while True:
            try:
                user_input = input(prompt).strip()
                
                if input_type == int:
                    value = int(user_input)
                    if min_val is not None and value < min_val:
                        print(f"  Error: El valor debe ser mayor o igual a {min_val}")
                        continue
                    if max_val is not None and value > max_val:
                        print(f"  Error: El valor debe ser menor o igual a {max_val}")
                        continue
                    return value
                else:
                    return user_input if user_input else None
            except ValueError:
                print(f"  Error: Ingreso inválido. Intente de nuevo.")
    
    @staticmethod
    def menu_principal():
        MenuInteractivo.print_header("ETL INTERACTIVO - MENÚ PRINCIPAL")
        
        opciones = [
            "Extraer datos de tabla específica",
            "Extraer datos con consulta SQL personalizada",
            "Salir"
        ]
        
        MenuInteractivo.print_menu(opciones)
        return MenuInteractivo.get_input("Seleccione una opción (1-3): ", int, 1, 3)
    
    @staticmethod
    def obtener_tablas_disponibles():
        try:
            conn = server_oltp_con()
            if conn is None:
                print("Error: No se pudo conectar a la base de datos OLTP")
                return []
            
            query = """
            SELECT TABLE_SCHEMA, TABLE_NAME 
            FROM INFORMATION_SCHEMA.TABLES 
            WHERE TABLE_TYPE = 'BASE TABLE'
            ORDER BY TABLE_SCHEMA, TABLE_NAME
            """
            
            df = pd.read_sql(query, conn)
            conn.close()
            
            tablas = [f"{row['TABLE_SCHEMA']}.{row['TABLE_NAME']}" for _, row in df.iterrows()]
            return tablas
        except Exception as e:
            print(f"Error al obtener tablas: {e}")
            return []
    
    @staticmethod
    def menu_seleccionar_tabla():
        """Menú para seleccionar una tabla"""
        MenuInteractivo.print_header("SELECCIONAR TABLA DE ORIGEN")
        
        print("Cargando tablas disponibles...")
        tablas = MenuInteractivo.obtener_tablas_disponibles()
        
        if not tablas:
            print("No se encontraron tablas disponibles.")
            return None
        
        print(f"Se encontraron {len(tablas)} tablas:\n")
        MenuInteractivo.print_menu(tablas)
        
        opcion = MenuInteractivo.get_input(f"Seleccione tabla (1-{len(tablas)}): ", int, 1, len(tablas))
        return tablas[opcion - 1]
    
    @staticmethod
    def menu_consulta_sql():
        """Menú para ingresar consulta SQL personalizada"""
        MenuInteractivo.print_header("CONSULTA SQL PERSONALIZADA")
        
        print("Ingrese su consulta SQL (escriba 'FIN' en una línea nueva para terminar):\n")
        lineas = []
        
        while True:
            linea = input()
            if linea.strip().upper() == "FIN":
                break
            lineas.append(linea)
        
        query = "\n".join(lineas)
        
        if not query.strip():
            print("Error: La consulta no puede estar vacía")
            return None
        
        return query
    
    @staticmethod
    def obtener_columnas_tabla(tabla):
        """Obtiene columnas de una tabla específica"""
        try:
            conn = server_oltp_con()
            if conn is None:
                return []
            
            # Parsear schema.table
            parts = tabla.split('.')
            schema = parts[0] if len(parts) > 1 else 'dbo'
            table_name = parts[1] if len(parts) > 1 else tabla
            
            query = f"""
            SELECT COLUMN_NAME 
            FROM INFORMATION_SCHEMA.COLUMNS 
            WHERE TABLE_SCHEMA = '{schema}' AND TABLE_NAME = '{table_name}'
            ORDER BY ORDINAL_POSITION
            """
            
            df = pd.read_sql(query, conn)
            conn.close()
            
            return df['COLUMN_NAME'].tolist()
        except Exception as e:
            print(f"Error al obtener columnas: {e}")
            return []
    
    @staticmethod
    def menu_seleccionar_columnas(tabla):
        MenuInteractivo.print_header(f"SELECCIONAR COLUMNAS - {tabla}")
        
        print("Cargando columnas disponibles...")
        columnas = MenuInteractivo.obtener_columnas_tabla(tabla)
        
        if not columnas:
            print("No se encontraron columnas o hubo un error")
            return None
        
        print(f"Columnas disponibles:\n")
        MenuInteractivo.print_menu(columnas)
        
        print("Ingrese los números de las columnas separados por comas (ej: 1,3,5)")
        print("O presione Enter para seleccionar TODAS las columnas:\n")
        
        entrada = input("Columnas a seleccionar: ").strip()
        
        if not entrada:
            return columnas  # Todas las columnas
        
        try:
            indices = [int(x.strip()) - 1 for x in entrada.split(",")]
            columnas_seleccionadas = [columnas[i] for i in indices if 0 <= i < len(columnas)]
            
            if not columnas_seleccionadas:
                print("Error: Selección inválida")
                return None
            
            return columnas_seleccionadas
        except (ValueError, IndexError):
            print("Error: Entrada inválida")
            return None
    
    @staticmethod
    def extraer_datos_tabla(tabla, columnas):
        """Extrae datos de una tabla específica"""
        try:
            conn = server_oltp_con()
            if conn is None:
                print("Error: No se pudo conectar a OLTP")
                return None
            
            columnas_str = ", ".join(columnas)
            query = f"SELECT {columnas_str} FROM {tabla}"
            
            print(f"\nEjecutando consulta...")
            df = pd.read_sql(query, conn)
            conn.close()
            
            print(f"✓ Datos extraídos exitosamente: {df.shape[0]} filas, {df.shape[1]} columnas")
            return df
        except Exception as e:
            print(f"Error al extraer datos: {e}")
            return None
    
    @staticmethod
    def extraer_datos_consulta(query):
        """Extrae datos usando una consulta SQL personalizada"""
        try:
            conn = server_oltp_con()
            if conn is None:
                print("Error: No se pudo conectar a OLTP")
                return None
            
            print(f"\nEjecutando consulta SQL...")
            df = pd.read_sql(query, conn)
            conn.close()
            
            print(f"✓ Datos extraídos exitosamente: {df.shape[0]} filas, {df.shape[1]} columnas")
            return df
        except Exception as e:
            print(f"Error al ejecutar consulta: {e}")
            return None
    
    @staticmethod
    def menu_transformaciones():
        """Menú para seleccionar transformaciones"""
        MenuInteractivo.print_header("SELECCIONAR TRANSFORMACIONES")
        
        opciones = [
            "TO_LOWER - Convertir a minúsculas",
            "TO_UPPER - Convertir a mayúsculas",
            "CONCAT - Concatenar columnas",
            "EXTRACT_YMDH - Extraer año, mes, día, hora",
            "Finalizar transformaciones"
        ]
        
        print("Transformaciones disponibles:\n")
        MenuInteractivo.print_menu(opciones)
        
        return MenuInteractivo.get_input(f"Seleccione transformación (1-{len(opciones)}): ", int, 1, len(opciones))
    
    @staticmethod
    def obtener_tablas_destino():
        """Obtiene lista de tablas del servidor DW"""
        try:
            conn = server_dw_con()
            if conn is None:
                print("Error: No se pudo conectar a la base de datos DW")
                return []
            
            query = """
            SELECT TABLE_SCHEMA, TABLE_NAME 
            FROM INFORMATION_SCHEMA.TABLES 
            WHERE TABLE_TYPE = 'BASE TABLE'
            ORDER BY TABLE_SCHEMA, TABLE_NAME
            """
            
            df = pd.read_sql(query, conn)
            conn.close()
            
            tablas = [f"{row['TABLE_SCHEMA']}.{row['TABLE_NAME']}" for _, row in df.iterrows()]
            return tablas
        except Exception as e:
            print(f"Error al obtener tablas: {e}")
            return []
    
    @staticmethod
    def menu_seleccionar_tabla_destino():
        """Menú para seleccionar tabla de destino en DW"""
        MenuInteractivo.print_header("SELECCIONAR TABLA DE DESTINO")
        
        print("Cargando tablas disponibles en DW...")
        tablas = MenuInteractivo.obtener_tablas_destino()
        
        if not tablas:
            print("No se encontraron tablas disponibles en el DW.")
            return None
        
        print(f"Se encontraron {len(tablas)} tablas:\n")
        MenuInteractivo.print_menu(tablas)
        
        opcion = MenuInteractivo.get_input(f"Seleccione tabla destino (1-{len(tablas)}): ", int, 1, len(tablas))
        return tablas[opcion - 1]
    
    @staticmethod
    def mostrar_preview_datos(df, max_filas=5):
        """Muestra un preview de los datos"""
        print("\n" + "="*60)
        print(f"Preview de datos ({min(max_filas, len(df))} de {len(df)} filas):")
        print("="*60)
        print(df.head(max_filas).to_string())
        print("="*60 + "\n")

import pandas as pd
from BD_CONEXION.conexion_dw import server_dw_con


def cargar_incremental(df_nuevo, tabla_destino, mapeo=None, columna_clave=None):
    try:
        # Si se proporciona mapeo, renombrar columnas según el mapeo
        if mapeo and isinstance(mapeo, dict):
            df_nuevo = df_nuevo.copy()
            
            # Crear DataFrame con columnas del destino (sin incluir columnas omitidas)
            df_mapeado = pd.DataFrame()
            for col_destino, col_origen in mapeo.items():
                if col_origen:
                    # Si hay columna origen, copiar datos
                    df_mapeado[col_destino] = df_nuevo[col_origen]
                # Si col_origen es None, simplemente NO incluir esa columna
            
            df_nuevo = df_mapeado
        
        # Determinar la columna clave (primer elemento del mapeo o primera columna)
        if columna_clave is None:
            if mapeo and isinstance(mapeo, dict):
                # Si existe mapeo, buscar primera columna que SÍ tenga origen
                for col_destino, col_origen in mapeo.items():
                    if col_origen:
                        columna_clave = col_destino
                        break
            
            if columna_clave is None:
                # Si no encontró en mapeo, usar primera columna del DataFrame
                columna_clave = df_nuevo.columns[0]
            
            print(f"  Usando columna '{columna_clave}' como identificador único")
        
        conexion = server_dw_con()
        if conexion is None:
            return {
                "exitoso": False,
                "mensaje": "No se pudo conectar a la base de datos",
                "nuevos_insertados": 0,
                "duplicados_encontrados": 0
            }
        
        cursor = conexion.cursor()
        
        # Obtener registros existentes en la tabla destino
        try:
            query_existentes = f"SELECT [{columna_clave}] FROM {tabla_destino}"
            df_existentes = pd.read_sql_query(query_existentes, conexion)
        except Exception as e:
            print(f"  Error consultando tabla: {str(e)}")
            df_existentes = pd.DataFrame()

        if df_existentes.empty:
            df_nuevos = df_nuevo.copy()
            duplicados = 0
            print(f"\n Tabla vacía - Se cargarán todos los {len(df_nuevo)} registros")
        else:
            # Comparar valores para encontrar duplicados
            valores_existentes = set(df_existentes[columna_clave].values)
            valores_nuevos = set(df_nuevo[columna_clave].values)
            
            valores_a_insertar = valores_nuevos - valores_existentes
            duplicados = len(valores_nuevos & valores_existentes)
            
            print(f"\n ANÁLISIS DE CARGA:")
            print(f"   Registros existentes en BD: {len(df_existentes)}")
            print(f"   Registros en archivo: {len(df_nuevo)}")
            print(f"   Registros nuevos a insertar: {len(valores_a_insertar)}")
            print(f"   Registros duplicados (no se insertarán): {duplicados}")
            
            # Filtrar solo los registros nuevos
            df_nuevos = df_nuevo[df_nuevo[columna_clave].isin(valores_a_insertar)].copy()

        if df_nuevos.empty:
            conexion.close()
            return {
                "exitoso": True,
                "mensaje": "✓ No hay registros nuevos para insertar",
                "nuevos_insertados": 0,
                "duplicados_encontrados": duplicados
            }
        
        columnas = ', '.join([f'[{col}]' for col in df_nuevos.columns])
        
        registros_insertados = 0
        registros_error = 0
        
        print(f"\n Insertando {len(df_nuevos)} registros...")
        
        for idx, fila in df_nuevos.iterrows():
            try:
                # Construir valores correctamente según tipo de dato
                valores_lista = []
                for col, val in zip(df_nuevos.columns, fila):
                    if pd.isna(val):
                        valores_lista.append("NULL")
                    elif isinstance(val, (int, float)):
                        # Para números, no agregar comillas
                        valores_lista.append(str(val))
                    else:
                        # Para strings, escapar comillas simples
                        val_str = str(val).replace("'", "''")
                        valores_lista.append(f"'{val_str}'")
                
                valores = ', '.join(valores_lista)
                
                # Usar el nombre de tabla directamente
                query_insert = f"INSERT INTO {tabla_destino} ({columnas}) VALUES ({valores})"
                cursor.execute(query_insert)
                registros_insertados += 1
            except Exception as e:
                registros_error += 1
        
        conexion.commit()
        cursor.close()
        conexion.close()
        
        return {
            "exitoso": True,
            "mensaje": f" Carga completada: {registros_insertados} registros insertados",
            "nuevos_insertados": registros_insertados,
            "duplicados_encontrados": duplicados,
            "errores": registros_error
        }
    
    except Exception as e:
        return {
            "exitoso": False,
            "mensaje": f"Error durante carga: {str(e)}",
            "nuevos_insertados": 0,
            "duplicados_encontrados": 0
        }

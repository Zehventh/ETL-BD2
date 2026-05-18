
import sys
from utils.menus import MenuInteractivo
from ETL.Transformaciones.to_lower import to_lower
from ETL.Transformaciones.to_upper import to_upper
from ETL.Transformaciones.concat import concat
from ETL.Transformaciones.extract_ymdh import extract_ymdh
from ETL.incremental import cargar_incremental

class ETLInteractivo:
    
    def __init__(self):
        self.df_actual = None
        self.transformaciones_aplicadas = []
    
    def ejecutar(self):
        try:
            while True:
                opcion = MenuInteractivo.menu_principal()
                
                if opcion == 1:
                    self.flujo_tabla_especifica()
                elif opcion == 2:
                    self.flujo_consulta_sql()
                elif opcion == 3:
                    print("\n¡Hasta luego!")
                    break
        except KeyboardInterrupt:
            print("\n\nProceso cancelado por el usuario.")
        except Exception as e:
            print(f"Error inesperado: {e}")
    
    def flujo_tabla_especifica(self):
        try:
            tabla = MenuInteractivo.menu_seleccionar_tabla()
            if tabla is None:
                return
            
            columnas = MenuInteractivo.menu_seleccionar_columnas(tabla)
            if columnas is None:
                return
            
            self.df_actual = MenuInteractivo.extraer_datos_tabla(tabla, columnas)
            if self.df_actual is None or self.df_actual.empty:
                print("ERROR: No se extrajeron datos de la tabla")
                return
        
            MenuInteractivo.mostrar_preview_datos(self.df_actual)
            
            if self.preguntar_continuar("¿Desea aplicar transformaciones?"):
                self.aplicar_transformaciones()
            
            if self.preguntar_continuar("¿Desea cargar los datos en el DW?"):
                self.cargar_datos()
            else:
                print("Operación cancelada.")
        
        except Exception as e:
            print(f"ERROR EN EXTRACCIÓN: {str(e)}")
    
    def flujo_consulta_sql(self):
        try:
            query = MenuInteractivo.menu_consulta_sql()
            if query is None or not query.strip():
                return
            
            self.df_actual = MenuInteractivo.extraer_datos_consulta(query)
            if self.df_actual is None or self.df_actual.empty:
                print("ERROR: No se extrajeron datos con la consulta SQL")
                return
            
            MenuInteractivo.mostrar_preview_datos(self.df_actual)

            if self.preguntar_continuar("¿Desea aplicar transformaciones?"):
                self.aplicar_transformaciones()
     
            if self.preguntar_continuar("¿Desea cargar los datos en el DW?"):
                self.cargar_datos()
            else:
                print("Operación cancelada.")
        
        except Exception as e:
            print(f"ERROR EN EXTRACCIÓN: {str(e)}")
    
    def aplicar_transformaciones(self):
        MenuInteractivo.print_header("APLICAR TRANSFORMACIONES")
        
        while True:
            opcion = MenuInteractivo.menu_transformaciones()
            
            if opcion == 1:
                self.aplicar_to_lower()
            elif opcion == 2:
                self.aplicar_to_upper()
            elif opcion == 3:
                self.aplicar_concat()
            elif opcion == 4:
                self.aplicar_extract_ymdh()
            elif opcion == 5:
                print("Transformaciones finalizadas\n")
                MenuInteractivo.mostrar_preview_datos(self.df_actual)
                break
    
    def aplicar_to_lower(self):
        try:
            print("\n" + "="*60)
            print("TRANSFORMACIÓN: TO_LOWER")
            print("="*60)
            
            print(f"Columnas disponibles:")
            columnas = self.df_actual.select_dtypes(include=['object']).columns.tolist()
            
            if not columnas:
                print("ERROR: No hay columnas de texto disponibles")
                return
            
            for i, col in enumerate(columnas, 1):
                print(f"  {i}. {col}")
            
            entrada = input("\nIngrese números de columnas (separadas por coma) o Enter para TODAS: ").strip()
            
            if entrada:
                indices = [int(x.strip()) - 1 for x in entrada.split(",")]
                columnas_seleccionadas = [columnas[i] for i in indices if 0 <= i < len(columnas)]
            else:
                columnas_seleccionadas = None
            
            self.df_actual = to_lower(self.df_actual, columnas_seleccionadas)
            self.transformaciones_aplicadas.append("TO_LOWER")
        except ValueError:
            print("ERROR EN TRANSFORMACIÓN: Entrada inválida")
        except Exception as e:
            print(f"ERROR EN TRANSFORMACIÓN: {str(e)}")
    
    def aplicar_to_upper(self):
        try:
            print("\n" + "="*60)
            print("TRANSFORMACIÓN: TO_UPPER")
            print("="*60)
            
            print(f"Columnas disponibles:")
            columnas = self.df_actual.select_dtypes(include=['object']).columns.tolist()
            
            if not columnas:
                print("ERROR: No hay columnas de texto disponibles")
                return
            
            for i, col in enumerate(columnas, 1):
                print(f"  {i}. {col}")
            
            entrada = input("\nIngrese números de columnas (separadas por coma) o Enter para TODAS: ").strip()
            
            if entrada:
                indices = [int(x.strip()) - 1 for x in entrada.split(",")]
                columnas_seleccionadas = [columnas[i] for i in indices if 0 <= i < len(columnas)]
            else:
                columnas_seleccionadas = None
            
            self.df_actual = to_upper(self.df_actual, columnas_seleccionadas)
            self.transformaciones_aplicadas.append("TO_UPPER")
        except ValueError:
            print("ERROR EN TRANSFORMACIÓN: Entrada inválida")
        except Exception as e:
            print(f"ERROR EN TRANSFORMACIÓN: {str(e)}")
    
    def aplicar_concat(self):
        """Aplica transformación CONCAT"""
        try:
            print("\n" + "="*60)
            print("TRANSFORMACIÓN: CONCAT")
            print("="*60)
            
            print("Columnas disponibles:")
            columnas = self.df_actual.columns.tolist()
            
            for i, col in enumerate(columnas, 1):
                print(f"  {i}. {col}")
            
            entrada = input("\nIngrese números de columnas a concatenar (separadas por coma): ").strip()
            
            indices = [int(x.strip()) - 1 for x in entrada.split(",")]
            columnas_seleccionadas = [columnas[i] for i in indices if 0 <= i < len(columnas)]
            
            if not columnas_seleccionadas:
                print("ERROR EN TRANSFORMACIÓN: Selección inválida")
                return
            
            separador = input("Ingrese separador (default: espacio): ").strip() or " "
            nombre_col = input("Nombre de la nueva columna (default: concatenado): ").strip() or "concatenado"
            
            self.df_actual = concat(self.df_actual, columnas_seleccionadas, separador, nombre_col)
            self.transformaciones_aplicadas.append("CONCAT")
        except ValueError:
            print("ERROR EN TRANSFORMACIÓN: Entrada inválida")
        except Exception as e:
            print(f"ERROR EN TRANSFORMACIÓN: {str(e)}")
    
    def aplicar_extract_ymdh(self):
        try:
            print("\n" + "="*60)
            print("TRANSFORMACIÓN: EXTRACT_YMDH")
            print("="*60)
            
            print("Columnas disponibles:")
            columnas = self.df_actual.columns.tolist()
            
            for i, col in enumerate(columnas, 1):
                print(f"  {i}. {col}")
            
            entrada = input("\nIngrese número de columna de fecha: ").strip()
            
            indice = int(entrada) - 1
            if 0 <= indice < len(columnas):
                columna_fecha = columnas[indice]
                self.df_actual = extract_ymdh(self.df_actual, columna_fecha)
                self.transformaciones_aplicadas.append("EXTRACT_YMDH")
            else:
                print("ERROR EN TRANSFORMACIÓN: Selección inválida")
        except ValueError:
            print("ERROR EN TRANSFORMACIÓN: Entrada inválida")
        except Exception as e:
            print(f"ERROR EN TRANSFORMACIÓN: {str(e)}")  

    def mapear_columnas(self, tabla_destino):
        from BD_CONEXION.conexion_dw import server_dw_con
        
        try:
            conexion = server_dw_con()
            if conexion is None:
                print("❌ ERROR EN CARGA: No se pudo conectar a la base de datos")
                return None
            
            try:
                cursor = conexion.cursor()
                query = f"SELECT TOP 0 * FROM {tabla_destino}"
                cursor.execute(query)
                columnas_destino = [desc[0] for desc in cursor.description]
                cursor.close()
            except Exception as e:
                conexion.close()
                print(f"❌ ERROR EN CARGA: No se pudo acceder a la tabla '{tabla_destino}'")
                print(f"   Verifique que la tabla existe y el nombre es correcto")
                print(f"   Detalle del error: {str(e)}")
                return None
            
            conexion.close()
            
            print("\n" + "="*60)
            print("MAPEO DE COLUMNAS")
            print("="*60)
            print("\n📊 Columnas del ORIGEN (datos a cargar):")
            columnas_origen = self.df_actual.columns.tolist()
            for i, col in enumerate(columnas_origen, 1):
                print(f"    {i}. {col}")
            
            print(f"\n📊 Columnas de la TABLA DESTINO: {tabla_destino}")
            for i, col in enumerate(columnas_destino, 1):
                print(f"    {i}. {col}")
            
            # Crear mapeo
            mapeo = {}
            print("\n" + "="*60)
            print("CONFIGURAR MAPEO")
            print("="*60)
            
            for idx_dest, dest_col in enumerate(columnas_destino, 1):
                print(f"\n[{idx_dest}/{len(columnas_destino)}] ¿Qué columna del origen va en '{dest_col}'?")
                for i, col in enumerate(columnas_origen, 1):
                    print(f"    {i}. {col}")
                print(f"    0. Omitir esta columna (NULL)")
                
                entrada = MenuInteractivo.get_input(f"  Seleccione (0-{len(columnas_origen)}): ").strip()
                try:
                    indice = int(entrada)
                    if indice == 0:
                        mapeo[dest_col] = None
                    elif 1 <= indice <= len(columnas_origen):
                        mapeo[dest_col] = columnas_origen[indice - 1]
                    else:
                        print(f"  ❌ Selección inválida, omitiendo esta columna")
                        mapeo[dest_col] = None
                except ValueError:
                    print(f"  ❌ Entrada inválida, omitiendo esta columna")
                    mapeo[dest_col] = None
            
            print("\n" + "="*60)
            print("✓ RESUMEN DEL MAPEO")
            print("="*60)
            print("\nORIGEN → DESTINO:")
            for dest, orig in mapeo.items():
                if orig:
                    print(f"  {orig:20} → {dest}")
                else:
                    print(f"  {'NULL':20} → {dest}")
            print("="*60)
            
            confirmacion = MenuInteractivo.get_input("\n¿Es correcto el mapeo? (s/n): ").strip().lower()
            if confirmacion not in ['s', 'si', 'yes']:
                print("Mapeo cancelado")
                return None
            
            return mapeo
        
        except Exception as e:
            print(f"❌ ERROR EN CARGA: {str(e)}")
            return None
    
    def cargar_datos(self):
        try:
            tabla_destino = MenuInteractivo.menu_seleccionar_tabla_destino()
            
            if tabla_destino is None:
                print("Operación cancelada")
                return
            
            print("\n" + "="*60)
            print("RESUMEN DE CARGA")
            print("="*60)
            print(f"Filas a cargar: {self.df_actual.shape[0]}")
            print(f"Columnas: {self.df_actual.shape[1]}")
            print(f"Tabla destino: {tabla_destino}")
            print(f"Transformaciones aplicadas: {', '.join(self.transformaciones_aplicadas) if self.transformaciones_aplicadas else 'Ninguna'}")
            print("="*60)
            
            mapeo = self.mapear_columnas(tabla_destino)
            if mapeo is None:
                print("Carga cancelada")
                return
            
            if MenuInteractivo.get_input("\n¿Confirma la carga? (s/n): ") in ['s', 'S', 'si', 'Si', 'SI']:
                print("\nProcesando carga automática...")
                resultado = cargar_incremental(self.df_actual, tabla_destino, mapeo)
                
                if resultado["exitoso"]:
                    print(f"\n✓ {resultado['mensaje']}")
                    self.transformaciones_aplicadas = []
                else:
                    print(f"\n❌ ERROR EN CARGA: {resultado['mensaje']}")
            else:
                print("Carga cancelada")
        
        except Exception as e:
            print(f"❌ ERROR EN CARGA: {str(e)}")
    
    @staticmethod
    def preguntar_continuar(mensaje):
        respuesta = input(f"\n{mensaje} (s/n): ").strip().lower()
        return respuesta in ['s', 'si', 'yes']


def main():
    print("\n" + "="*60)
    print("  BIENVENIDO AL ETL INTERACTIVO")
    print("="*60)
    print("\nEste programa le permite:")
    print("  • Extraer datos de tablas o consultas SQL")
    print("  • Aplicar transformaciones a los datos")
    print("  • Cargar los datos en el Data Warehouse")
    
    try:
        etl = ETLInteractivo()
        etl.ejecutar()
    except Exception as e:
        print(f"Error fatal: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()

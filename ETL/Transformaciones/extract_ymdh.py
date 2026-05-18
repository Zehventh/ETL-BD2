import pandas as pd

def extract_ymdh(df, date_column):

    try:
        df_copy = df.copy()
        
        if date_column not in df_copy.columns:
            print(f"Error: La columna '{date_column}' no existe")
            return df_copy
        
        if not pd.api.types.is_datetime64_any_dtype(df_copy[date_column]):
            df_copy[date_column] = pd.to_datetime(df_copy[date_column], errors='coerce')
        
        # Preguntar qué componentes extraer
        print("\n" + "="*60)
        print("SELECCIONAR COMPONENTES A EXTRAER")
        print("="*60)
        print("¿Qué componentes desea extraer de la fecha?")
        print("  1. Año (YYYY)")
        print("  2. Mes (MM)")
        print("  3. Día (DD)")
        print("  4. Hora (HH)")
        
        componentes_disponibles = {
            '1': ('year', 'Año'),
            '2': ('month', 'Mes'),
            '3': ('day', 'Día'),
            '4': ('hour', 'Hora')
        }
        
        entrada = input("\nIngrese números separados por coma (ej: 1,2,3) o 'todos' para extraer todo: ").strip().lower()
        
        componentes_a_extraer = []
        if entrada == 'todos':
            componentes_a_extraer = ['year', 'month', 'day', 'hour']
        elif entrada:
            try:
                numeros = [x.strip() for x in entrada.split(',')]
                for num in numeros:
                    if num in componentes_disponibles:
                        componentes_a_extraer.append(componentes_disponibles[num][0])
            except:
                print("Entrada inválida, extrayendo todos los componentes")
                componentes_a_extraer = ['year', 'month', 'day', 'hour']
        else:
            print("Opción vacía, extrayendo todos los componentes")
            componentes_a_extraer = ['year', 'month', 'day', 'hour']
        
        # Extraer los componentes seleccionados
        if 'year' in componentes_a_extraer:
            df_copy['year'] = df_copy[date_column].dt.year
        if 'month' in componentes_a_extraer:
            df_copy['month'] = df_copy[date_column].dt.month
        if 'day' in componentes_a_extraer:
            df_copy['day'] = df_copy[date_column].dt.day
        if 'hour' in componentes_a_extraer:
            df_copy['hour'] = df_copy[date_column].dt.hour
        
        print(f"\n Transformación EXTRACT_YMDH aplicada a '{date_column}'")
        print(f"Columnas creadas: {', '.join(componentes_a_extraer)}")
        return df_copy
    except Exception as e:
        print(f"Error al aplicar transformación EXTRACT_YMDH: {e}")
        return df

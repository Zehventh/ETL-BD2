def concat(df, columns, separator=" ", new_column_name="concatenado"):
    try:
        df_copy = df.copy()
        
        missing_cols = [col for col in columns if col not in df_copy.columns]
        if missing_cols:
            print(f"Advertencia: Las siguientes columnas no existen: {missing_cols}")
            columns = [col for col in columns if col in df_copy.columns]
        
        if not columns:
            print("Error: No hay columnas válidas para concatenar")
            return df_copy
        
        # Obtener posición de la primera columna a concatenar
        posicion = df_copy.columns.get_loc(columns[0])
        
        # Crear columna concatenada
        df_copy[new_column_name] = df_copy[columns].astype(str).agg(separator.join, axis=1)
        
        # Eliminar las columnas originales que fueron concatenadas
        df_copy = df_copy.drop(columns=columns)
        
        # Insertar la nueva columna en la posición original
        columnas_ordenadas = list(df_copy.columns)
        columnas_ordenadas.insert(posicion, new_column_name)
        columnas_ordenadas.remove(new_column_name)
        df_copy = df_copy[columnas_ordenadas]
        
        print(f" Transformación CONCAT aplicada: columnas concatenadas en '{new_column_name}'")
        print(f"  Columnas eliminadas: {', '.join(columns)}")
        return df_copy
    except Exception as e:
        print(f" ERROR EN TRANSFORMACIÓN: {e}")
        return df

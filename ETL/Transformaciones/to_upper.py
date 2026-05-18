

def to_upper(df, columns=None):
    try:
        df_copy = df.copy()
        
        if columns is None:
            for col in df_copy.select_dtypes(include=['object']).columns:
                df_copy[col] = df_copy[col].str.upper()
        else:
            for col in columns:
                if col in df_copy.columns:
                    df_copy[col] = df_copy[col].astype(str).str.upper()
                else:
                    print(f"Advertencia: La columna '{col}' no existe")
        
        print(f"Transformación TO_UPPER aplicada exitosamente")
        return df_copy
    except Exception as e:
        print(f"Error al aplicar transformación TO_UPPER: {e}")
        return df

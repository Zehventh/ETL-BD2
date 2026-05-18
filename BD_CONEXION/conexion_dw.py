import os
import pyodbc
from dotenv import load_dotenv

load_dotenv()

print("CONECTANDO A DW")

def server_dw_con():
    try:
        if os.getenv ('DB_DW_AUTH') == 'windows':
            conn_str = (
                'DRIVER={ODBC Driver 17 for SQL Server};'
                f'SERVER={os.getenv("DB_DW_SERVER")};'
                f'DATABASE={os.getenv("DB_DW_NAME")};'
                'Trusted_Connection=yes;'
            )
        else:
            conn_str = (
                'DRIVER={ODBC Driver 17 for SQL Server};'
                f'SERVER={os.getenv("DB_DW_SERVER")};'
                f'DATABASE={os.getenv("DB_DW_NAME")};'
                f'UID={os.getenv("DB_DW_USER")};'
                f'PWD={os.getenv("DB_DW_PASSWORD")};'
            )

        connection=pyodbc.connect(conn_str)
        print("Conexion exitosa")
        return connection
    except Exception as e:
        print("Error de conexion:", e)
        return None
    
server_dw_con()
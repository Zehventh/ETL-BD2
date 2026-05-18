import os
import pyodbc
from dotenv import load_dotenv

load_dotenv()

print('CONECTANDO A OLTP')

def server_oltp_con():
    try:
        if os.getenv ('DB_OLTP_AUTH') == 'windows':
            conn_str = (
                'DRIVER={ODBC Driver 17 for SQL Server};'
                f'SERVER={os.getenv("DB_OLTP_SERVER")};'
                f'DATABASE={os.getenv("DB_OLTP_NAME")};'
                'Trusted_Connection=yes;'
            )
        else:
            conn_str = (
                'DRIVER={ODBC Driver 17 for SQL Server};'
                f'SERVER={os.getenv("DB_OLTP_SERVER")};'
                f'DATABASE={os.getenv("DB_OLTP_NAME")};'
                f'UID={os.getenv("DB_OLTP_USER")};'
                f'PWD={os.getenv("DB_OLTP_PASSWORD")};'
            )

        connection=pyodbc.connect(conn_str)
        print("Conexion exitosa")
        return connection
    except Exception as e:
        print("Error de conexion:", e)
        return None
    
server_oltp_con()



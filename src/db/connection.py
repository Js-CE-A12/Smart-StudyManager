try:
    import pymysql
except ImportError:
    raise ImportError("Missing dependency 'pymysql'. Install it with: pip install pymysql") from None
from dotenv import load_dotenv
import os

# Carga las variables del .env
load_dotenv()

def get_connection():
    """
    Crea y retorna una conexión a MySQL usando pymysql
    """
    try:
        connection = pymysql.connect(
            host=os.getenv("DB_HOST"),
            user=os.getenv("DB_USER"),
            password=os.getenv("DB_PASSWORD"),
            database=os.getenv("DB_NAME"),
            charset='utf8mb4',
            cursorclass=pymysql.cursors.DictCursor
        )
        return connection
    except Exception as e:
        print(f"❌ ERROR en get_connection: {e}")
        raise
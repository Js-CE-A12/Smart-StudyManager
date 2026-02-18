import sys
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.append(BASE_DIR)

print("=" * 50)
print("PROBANDO CONEXIÓN A BASE DE DATOS")
print("=" * 50)

try:
    from db.connection import get_connection
    print("✓ Módulo de conexión importado correctamente")
    
    conn = get_connection()
    print("✓ Conexión establecida correctamente")
    
    cursor = conn.cursor()
    cursor.execute("SHOW TABLES")
    tables = cursor.fetchall()
    
    print(f"\n✓ Tablas en la base de datos: {tables}")
    
    cursor.execute("DESCRIBE study_data")
    columns = cursor.fetchall()
    
    print("\n✓ Estructura de la tabla study_data:")
    for col in columns:
        print(f"  - {col}")
    
    cursor.close()
    conn.close()
    print("\n✓ TODO FUNCIONA CORRECTAMENTE")
    
except Exception as e:
    print(f"\n❌ ERROR: {e}")
    import traceback
    traceback.print_exc()

print("=" * 50)
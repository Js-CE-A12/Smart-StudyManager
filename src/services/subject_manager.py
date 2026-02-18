from db.connection import get_connection
from models.subject import Subject
import traceback


def add_subject(subject: Subject):
    """Añade una nueva materia"""
    conn = None
    cursor = None
    try:
        conn = get_connection()
        cursor = conn.cursor()

        query = """
            INSERT INTO subjects (name, description, color)
            VALUES (%s, %s, %s)
        """
        
        cursor.execute(query, (subject.name, subject.description, subject.color))
        conn.commit()
        
        subject.id = cursor.lastrowid  # Obtener el ID generado
        print(f"✓ Materia '{subject.name}' añadida con ID: {subject.id}")
        
        return subject.id

    except Exception as e:
        print(f"ERROR añadiendo materia: {e}")
        traceback.print_exc()
        raise
        
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()


def list_subjects():
    """Lista todas las materias"""
    conn = None
    cursor = None
    try:
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("SELECT * FROM subjects ORDER BY name ASC")
        data = cursor.fetchall()
        
        return data
        
    except Exception as e:
        print(f"ERROR listando materias: {e}")
        traceback.print_exc()
        raise
        
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()


def delete_subject(subject_id):
    """Elimina una materia (y todas sus sesiones por CASCADE)"""
    conn = None
    cursor = None
    try:
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("DELETE FROM subjects WHERE id = %s", (subject_id,))
        conn.commit()
        
        print(f"✓ Materia ID {subject_id} eliminada")

    except Exception as e:
        print(f" ERROR eliminando materia: {e}")
        traceback.print_exc()
        raise
        
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()


def get_subject_by_id(subject_id):
    """Obtiene una materia por su ID"""
    conn = None
    cursor = None
    try:
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("SELECT * FROM subjects WHERE id = %s", (subject_id,))
        data = cursor.fetchone()
        
        return data
        
    except Exception as e:
        print(f"ERROR obteniendo materia: {e}")
        traceback.print_exc()
        raise
        
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()
from db.connection import get_connection
from models.study_session import StudySession
import traceback


def add_study_session(session: StudySession):
    conn = None
    cursor = None
    try:
        conn = get_connection()
        cursor = conn.cursor()

        query = """
            INSERT INTO study_data (subject_id, hours_spent, performance, notes)
            VALUES (%s, %s, %s, %s)
        """
        
        cursor.execute(query, (session.subject_id, session.hours_spent, session.performance, session.notes))
        conn.commit()
        
        print(f"✓ Sesión añadida para subject_id: {session.subject_id}")

    except Exception as e:
        print(f"ERROR añadiendo sesión: {e}")
        traceback.print_exc()
        raise
        
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()


def list_study_sessions():
    """Lista todas las sesiones con el nombre de la materia (JOIN)"""
    conn = None
    cursor = None
    try:
        conn = get_connection()
        cursor = conn.cursor()

        query = """
            SELECT 
                sd.id,
                sd.subject_id,
                s.name as subject_name,
                s.color as subject_color,
                sd.hours_spent,
                sd.performance,
                sd.notes,
                sd.date_added
            FROM study_data sd
            INNER JOIN subjects s ON sd.subject_id = s.id
            ORDER BY sd.date_added DESC
        """
        
        cursor.execute(query)
        data = cursor.fetchall()
        
        return data
        
    except Exception as e:
        print(f"ERROR listando sesiones: {e}")
        traceback.print_exc()
        raise
        
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()


def get_sessions_by_subject(subject_id):
    """Obtiene todas las sesiones de una materia específica"""
    conn = None
    cursor = None
    try:
        conn = get_connection()
        cursor = conn.cursor()

        query = """
            SELECT * FROM study_data 
            WHERE subject_id = %s 
            ORDER BY date_added DESC
        """
        
        cursor.execute(query, (subject_id,))
        data = cursor.fetchall()
        
        return data
        
    except Exception as e:
        print(f"ERROR obteniendo sesiones: {e}")
        traceback.print_exc()
        raise
        
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()
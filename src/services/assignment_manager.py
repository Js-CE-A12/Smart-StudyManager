from db.connection import get_connection
from models.assignment import Assignment
import traceback


def add_assignment(assignment: Assignment):
    """Añade una nueva tarea"""
    conn = None
    cursor = None
    try:
        conn = get_connection()
        cursor = conn.cursor()

        query = """
            INSERT INTO assignments 
            (subject_id, title, description, due_date, status, priority)
            VALUES (%s, %s, %s, %s, %s, %s)
        """
        
        cursor.execute(query, ( assignment.subject_id, assignment.title, assignment.description,assignment.due_date,
            assignment.status,
            assignment.priority
        ))
        conn.commit()
        
        assignment.id = cursor.lastrowid
        print(f"✓ Assignment '{assignment.title}' added with ID: {assignment.id}")
        
        return assignment.id

    except Exception as e:
        print(f"ERROR adding assignment: {e}")
        traceback.print_exc()
        raise
        
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()


def list_assignments(subject_id=None, status=None):
    """Lista todas las tareas, opcionalmente filtradas por materia o estado"""
    conn = None
    cursor = None
    try:
        conn = get_connection()
        cursor = conn.cursor()

        query = """
            SELECT 
                a.id,
                a.subject_id,
                s.name as subject_name,
                s.color as subject_color,
                a.title,
                a.description,
                a.due_date,
                a.status,
                a.priority,
                a.created_at
            FROM assignments a
            INNER JOIN subjects s ON a.subject_id = s.id
            WHERE 1=1
        """
        
        params = []
        
        if subject_id:
            query += " AND a.subject_id = %s"
            params.append(subject_id)
            
        if status:
            query += " AND a.status = %s"
            params.append(status)
        
        query += " ORDER BY a.due_date ASC"
        
        cursor.execute(query, params)
        data = cursor.fetchall()
        
        return data
        
    except Exception as e:
        print(f"ERROR listing assignments: {e}")
        traceback.print_exc()
        raise
        
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()


def update_assignment_status(assignment_id, new_status):
    """Actualiza el estado de una tarea"""
    conn = None
    cursor = None
    try:
        conn = get_connection()
        cursor = conn.cursor()

        query = "UPDATE assignments SET status = %s WHERE id = %s"
        cursor.execute(query, (new_status, assignment_id))
        conn.commit()
        
        print(f"✓ Assignment {assignment_id} status updated to '{new_status}'")

    except Exception as e:
        print(f"❌ ERROR updating assignment: {e}")
        traceback.print_exc()
        raise
        
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()


def delete_assignment(assignment_id):
    """Elimina una tarea"""
    conn = None
    cursor = None
    try:
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("DELETE FROM assignments WHERE id = %s", (assignment_id,))
        conn.commit()
        
        print(f"✓ Assignment {assignment_id} deleted")

    except Exception as e:
        print(f"❌ ERROR deleting assignment: {e}")
        traceback.print_exc()
        raise
        
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()


def get_assignments_by_date(date):
    """Obtiene todas las tareas para una fecha específica"""
    conn = None
    cursor = None
    try:
        conn = get_connection()
        cursor = conn.cursor()

        query = """
            SELECT 
                a.*,
                s.name as subject_name,
                s.color as subject_color
            FROM assignments a
            INNER JOIN subjects s ON a.subject_id = s.id
            WHERE a.due_date = %s
            ORDER BY a.priority DESC
        """
        
        cursor.execute(query, (date,))
        data = cursor.fetchall()
        
        return data
        
    except Exception as e:
        print(f"ERROR getting assignments by date: {e}")
        traceback.print_exc()
        raise
        
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()
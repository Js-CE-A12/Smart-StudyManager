class Assignment:
    def __init__(self, subject_id, title, due_date, description="", 
                 status="pending", priority="medium", id=None):
        self.id = id
        self.subject_id = subject_id
        self.title = title
        self.description = description
        self.due_date = due_date  # Formato: 'YYYY-MM-DD'
        self.status = status  # 'pending', 'in_progress', 'completed'
        self.priority = priority  # 'low', 'medium', 'high'
        
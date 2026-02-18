class Subject:
    def __init__(self, name: str, description: str = "", color: str = "#3498db", id: int = None):
        self.name = name
        self.description = description
        self.color = color
        self.id = id
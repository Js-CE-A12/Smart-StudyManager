import sys
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.append(BASE_DIR)

from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLineEdit, 
    QTextEdit, QLabel, QApplication, QComboBox, QTabWidget, QColorDialog,
    QDateEdit, QTextBrowser
)
from PyQt5.QtGui import QColor
from PyQt5.QtCore import QDate

from services.study_manager import add_study_session, list_study_sessions
from services.subject_manager import add_subject, list_subjects, delete_subject
from services.assignment_manager import (
    add_assignment, list_assignments, update_assignment_status, delete_assignment
)
from models.study_session import StudySession
from models.subject import Subject
from models.assignment import Assignment


class MainWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Smart Study Manager")
        self.setGeometry(200, 200, 700, 600)

        # Crear tabs
        self.tabs = QTabWidget()
        
        # Tab 1: Sesiones de estudio
        self.sessions_tab = QWidget()
        self.init_sessions_tab()
        
        # Tab 2: Gestión de materias
        self.subjects_tab = QWidget()
        self.init_subjects_tab()
        
        # Tab 3: Asignaciones/Tareas
        self.assignments_tab = QWidget()
        self.init_assignments_tab()
        
        self.tabs.addTab(self.sessions_tab, "📚 Study Sessions")
        self.tabs.addTab(self.subjects_tab, "📖 Manage Subjects")
        self.tabs.addTab(self.assignments_tab, "📝 Assignments")
        
        # Layout principal
        main_layout = QVBoxLayout()
        main_layout.addWidget(self.tabs)
        self.setLayout(main_layout)
        
        # Cargar materias al iniciar
        self.load_subjects()

    # ==================== TAB 1: SESIONES ====================
    
    def init_sessions_tab(self):
        layout = QVBoxLayout()
        
        # Selector de materia (ComboBox)
        self.subject_label = QLabel("Select Subject:")
        self.subject_combo = QComboBox()
        
        # Inputs
        self.hours_label = QLabel("Hours Spent:")
        self.hours_input = QLineEdit()
        
        self.perf_label = QLabel("Performance (0–100):")
        self.performance_input = QLineEdit()
        
        self.notes_label = QLabel("Notes:")
        self.notes_input = QLineEdit()
        
        # Botones
        self.add_session_btn = QPushButton("Add Study Session")
        self.add_session_btn.clicked.connect(self.add_session)
        
        self.show_sessions_btn = QPushButton("List All Sessions")
        self.show_sessions_btn.clicked.connect(self.show_sessions)
        
        # Output
        self.sessions_output = QTextEdit()
        self.sessions_output.setReadOnly(True)
        
        # Agregar al layout
        layout.addWidget(self.subject_label)
        layout.addWidget(self.subject_combo)
        layout.addWidget(self.hours_label)
        layout.addWidget(self.hours_input)
        layout.addWidget(self.perf_label)
        layout.addWidget(self.performance_input)
        layout.addWidget(self.notes_label)
        layout.addWidget(self.notes_input)
        layout.addWidget(self.add_session_btn)
        layout.addWidget(self.show_sessions_btn)
        layout.addWidget(self.sessions_output)
        
        self.sessions_tab.setLayout(layout)

    def load_subjects(self):
        """Carga las materias en los ComboBox"""
        try:
            # Limpiar ambos ComboBox
            self.subject_combo.clear()
            self.assignment_subject_combo.clear()
            self.filter_subject_combo.clear()
            
            subjects = list_subjects()
            
            if not subjects:
                self.subject_combo.addItem("No subjects available - Add one first!", None)
                self.assignment_subject_combo.addItem("No subjects available - Add one first!", None)
                return
            
            # Agregar opción "All Subjects" solo al filtro
            self.filter_subject_combo.addItem("All Subjects", None)
            
            for subject in subjects:
                # Guardar el ID como dato del item
                self.subject_combo.addItem(subject['name'], subject['id'])
                self.assignment_subject_combo.addItem(subject['name'], subject['id'])
                self.filter_subject_combo.addItem(subject['name'], subject['id'])
                
        except Exception as e:
            self.sessions_output.setText(f"❌ ERROR loading subjects: {e}")

    def add_session(self):
        try:
            # Obtener el subject_id del ComboBox
            subject_id = self.subject_combo.currentData()
            
            if subject_id is None:
                self.sessions_output.setText("❌ ERROR: Please add a subject first!")
                return
            
            hours = self.hours_input.text()
            performance = self.performance_input.text()
            notes = self.notes_input.text()

            if hours.strip() == "" or performance.strip() == "":
                self.sessions_output.setText(" ERROR: Fill all required fields.")
                return

            hours = float(hours)
            performance = int(performance)

            if not (0 <= performance <= 100):
                self.sessions_output.setText(" ERROR: Performance must be 0–100.")
                return

            session = StudySession(subject_id, hours, performance, notes)
            add_study_session(session)
            
            self.sessions_output.setText("Study session added successfully!")
            
            # Limpiar campos
            self.hours_input.clear()
            self.performance_input.clear()
            self.notes_input.clear()

        except ValueError:
            self.sessions_output.setText("❌ ERROR: Invalid number format.")
        except Exception as e:
            self.sessions_output.setText(f"❌ ERROR: {e}")

    def show_sessions(self):
        try:
            sessions = list_study_sessions()
            
            if not sessions:
                self.sessions_output.setText("No sessions found.")
                return

            text = "📚 STUDY SESSIONS:\n\n"
            for s in sessions:
                text += f"ID: {s['id']} | 📖 {s['subject_name']} | ⏱ {s['hours_spent']}h | 📊 {s['performance']}% | 📝 {s['notes']}\n"

            self.sessions_output.setText(text)
            
        except Exception as e:
            self.sessions_output.setText(f"❌ ERROR: {e}")

    # ==================== TAB 2: MATERIAS ====================
    
    def init_subjects_tab(self):
        layout = QVBoxLayout()
        
        # Inputs para nueva materia
        self.new_subject_label = QLabel("Subject Name:")
        self.new_subject_input = QLineEdit()
        
        self.subject_desc_label = QLabel("Description (optional):")
        self.subject_desc_input = QLineEdit()
        
        # Selector de color
        color_layout = QHBoxLayout()
        self.color_label = QLabel("Color:")
        self.color_btn = QPushButton("Choose Color")
        self.color_btn.clicked.connect(self.choose_color)
        self.selected_color = "#3498db"  # Color por defecto
        self.color_preview = QLabel("   ")
        self.color_preview.setStyleSheet(f"background-color: {self.selected_color}; border: 1px solid black;")
        color_layout.addWidget(self.color_label)
        color_layout.addWidget(self.color_btn)
        color_layout.addWidget(self.color_preview)
        color_layout.addStretch()
        
        # Botones
        self.add_subject_btn = QPushButton("Add Subject")
        self.add_subject_btn.clicked.connect(self.add_new_subject)
        
        self.refresh_subjects_btn = QPushButton("Refresh Subject List")
        self.refresh_subjects_btn.clicked.connect(self.show_subjects)
        
        # Output
        self.subjects_output = QTextEdit()
        self.subjects_output.setReadOnly(True)
        
        # Agregar al layout
        layout.addWidget(self.new_subject_label)
        layout.addWidget(self.new_subject_input)
        layout.addWidget(self.subject_desc_label)
        layout.addWidget(self.subject_desc_input)
        layout.addLayout(color_layout)
        layout.addWidget(self.add_subject_btn)
        layout.addWidget(self.refresh_subjects_btn)
        layout.addWidget(self.subjects_output)
        
        self.subjects_tab.setLayout(layout)

    def choose_color(self):
        """Abre un selector de color"""
        color = QColorDialog.getColor()
        if color.isValid():
            self.selected_color = color.name()
            self.color_preview.setStyleSheet(f"background-color: {self.selected_color}; border: 1px solid black;")

    def add_new_subject(self):
        try:
            name = self.new_subject_input.text().strip()
            description = self.subject_desc_input.text().strip()
            
            if name == "":
                self.subjects_output.setText("❌ ERROR: Subject name is required.")
                return
            
            subject = Subject(name, description, self.selected_color)
            add_subject(subject)
            
            self.subjects_output.setText(f"✔ Subject '{name}' added successfully!")
            
            # Limpiar campos
            self.new_subject_input.clear()
            self.subject_desc_input.clear()
            
            # Recargar los ComboBox
            self.load_subjects()
            
        except Exception as e:
            self.subjects_output.setText(f"❌ ERROR: {e}")

    def show_subjects(self):
        try:
            subjects = list_subjects()
            
            if not subjects:
                self.subjects_output.setText("No subjects found.")
                return

            text = "📖 SUBJECTS:\n\n"
            for s in subjects:
                text += f"ID: {s['id']} | 📚 {s['name']} | 📝 {s['description']} | 🎨 Color: {s['color']}\n"

            self.subjects_output.setText(text)
            
        except Exception as e:
            self.subjects_output.setText(f"❌ ERROR: {e}")

    # ==================== TAB 3: ASSIGNMENTS ====================
    
    def init_assignments_tab(self):
        layout = QVBoxLayout()
        
        # ===== SECCIÓN: Añadir nueva tarea =====
        add_section = QLabel("➕ Add New Assignment")
        add_section.setStyleSheet("font-weight: bold; font-size: 14px;")
        
        # Selector de materia
        self.assignment_subject_label = QLabel("Subject:")
        self.assignment_subject_combo = QComboBox()
        
        # Título
        self.assignment_title_label = QLabel("Title:")
        self.assignment_title_input = QLineEdit()
        self.assignment_title_input.setPlaceholderText("e.g., Math Homework Chapter 5")
        
        # Descripción
        self.assignment_desc_label = QLabel("Description (optional):")
        self.assignment_desc_input = QLineEdit()
        self.assignment_desc_input.setPlaceholderText("e.g., Complete exercises 1-20")
        
        # Fecha de entrega
        self.assignment_date_label = QLabel("Due Date:")
        self.assignment_date_input = QDateEdit()
        self.assignment_date_input.setCalendarPopup(True)
        self.assignment_date_input.setDate(QDate.currentDate().addDays(1))
        self.assignment_date_input.setDisplayFormat("yyyy-MM-dd")
        
        # Prioridad
        self.assignment_priority_label = QLabel("Priority:")
        self.assignment_priority_combo = QComboBox()
        self.assignment_priority_combo.addItems(["low", "medium", "high"])
        self.assignment_priority_combo.setCurrentText("medium")
        
        # Botón añadir
        self.add_assignment_btn = QPushButton("Add Assignment")
        self.add_assignment_btn.clicked.connect(self.add_new_assignment)
        self.add_assignment_btn.setStyleSheet("background-color: #27ae60; color: white; font-weight: bold; padding: 8px;")
        
        # ===== SECCIÓN: Filtros =====
        filter_section = QLabel("🔍 Filter Assignments")
        filter_section.setStyleSheet("font-weight: bold; font-size: 14px; margin-top: 15px;")
        
        filter_layout = QHBoxLayout()
        
        self.filter_subject_label = QLabel("Subject:")
        self.filter_subject_combo = QComboBox()
        
        self.filter_status_label = QLabel("Status:")
        self.filter_status_combo = QComboBox()
        self.filter_status_combo.addItems(["All", "pending", "in_progress", "completed"])
        
        self.filter_btn = QPushButton("Apply Filters")
        self.filter_btn.clicked.connect(self.show_assignments)
        
        filter_layout.addWidget(self.filter_subject_label)
        filter_layout.addWidget(self.filter_subject_combo)
        filter_layout.addWidget(self.filter_status_label)
        filter_layout.addWidget(self.filter_status_combo)
        filter_layout.addWidget(self.filter_btn)
        
        # ===== SECCIÓN: Lista de tareas =====
        self.assignments_output = QTextBrowser()
        self.assignments_output.setOpenExternalLinks(False)
        
        # Botón para marcar como completada
        action_layout = QHBoxLayout()
        self.mark_complete_label = QLabel("Assignment ID:")
        self.mark_complete_input = QLineEdit()
        self.mark_complete_input.setPlaceholderText("Enter ID")
        self.mark_complete_input.setMaximumWidth(100)
        
        self.mark_complete_btn = QPushButton("Mark as Completed")
        self.mark_complete_btn.clicked.connect(self.mark_assignment_complete)
        
        self.delete_assignment_btn = QPushButton("Delete Assignment")
        self.delete_assignment_btn.clicked.connect(self.delete_assignment_by_id)
        self.delete_assignment_btn.setStyleSheet("background-color: #e74c3c; color: white;")
        
        action_layout.addWidget(self.mark_complete_label)
        action_layout.addWidget(self.mark_complete_input)
        action_layout.addWidget(self.mark_complete_btn)
        action_layout.addWidget(self.delete_assignment_btn)
        action_layout.addStretch()
        
        # Agregar todo al layout
        layout.addWidget(add_section)
        layout.addWidget(self.assignment_subject_label)
        layout.addWidget(self.assignment_subject_combo)
        layout.addWidget(self.assignment_title_label)
        layout.addWidget(self.assignment_title_input)
        layout.addWidget(self.assignment_desc_label)
        layout.addWidget(self.assignment_desc_input)
        layout.addWidget(self.assignment_date_label)
        layout.addWidget(self.assignment_date_input)
        layout.addWidget(self.assignment_priority_label)
        layout.addWidget(self.assignment_priority_combo)
        layout.addWidget(self.add_assignment_btn)
        
        layout.addWidget(filter_section)
        layout.addLayout(filter_layout)
        
        layout.addWidget(QLabel("📋 Assignments List:"))
        layout.addWidget(self.assignments_output)
        layout.addLayout(action_layout)
        
        self.assignments_tab.setLayout(layout)

    def add_new_assignment(self):
        try:
            subject_id = self.assignment_subject_combo.currentData()
            
            if subject_id is None:
                self.assignments_output.setText("❌ ERROR: Please add a subject first!")
                return
            
            title = self.assignment_title_input.text().strip()
            description = self.assignment_desc_input.text().strip()
            due_date = self.assignment_date_input.date().toString("yyyy-MM-dd")
            priority = self.assignment_priority_combo.currentText()
            
            if title == "":
                self.assignments_output.setText("❌ ERROR: Title is required.")
                return
            
            assignment = Assignment(
                subject_id=subject_id,
                title=title,
                due_date=due_date,
                description=description,
                status="pending",
                priority=priority
            )
            
            add_assignment(assignment)
            
            self.assignments_output.setText(f"✔ Assignment '{title}' added successfully!")
            
            # Limpiar campos
            self.assignment_title_input.clear()
            self.assignment_desc_input.clear()
            self.assignment_date_input.setDate(QDate.currentDate().addDays(1))
            self.assignment_priority_combo.setCurrentText("medium")
            
            # Actualizar lista
            self.show_assignments()
            
        except Exception as e:
            self.assignments_output.setText(f"❌ ERROR: {e}")

    def show_assignments(self):
        try:
            # Obtener filtros
            subject_id = self.filter_subject_combo.currentData()
            status = self.filter_status_combo.currentText()
            
            if status == "All":
                status = None
            
            # Obtener tareas filtradas
            assignments = list_assignments(subject_id=subject_id, status=status)
            
            if not assignments:
                self.assignments_output.setText("No assignments found with the selected filters.")
                return
            
            # Construir HTML con colores
            html = "<h3>📝 Assignments</h3>"
            
            for a in assignments:
                # Color según prioridad
                priority_colors = {
                    'high': '#e74c3c',
                    'medium': '#f39c12',
                    'low': '#95a5a6'
                }
                priority_color = priority_colors.get(a['priority'], '#95a5a6')
                
                # Color según estado
                status_colors = {
                    'pending': '#3498db',
                    'in_progress': '#f39c12',
                    'completed': '#27ae60'
                }
                status_color = status_colors.get(a['status'], '#95a5a6')
                
                # Emoji según estado
                status_emoji = {
                    'pending': '⏳',
                    'in_progress': '🔄',
                    'completed': '✅'
                }
                emoji = status_emoji.get(a['status'], '📝')
                
                html += f"""
                <div style='border: 2px solid {a['subject_color']}; padding: 10px; margin: 10px 0; border-radius: 5px;'>
                    <p style='margin: 5px 0;'>
                        <b>ID:</b> {a['id']} | 
                        <b>📖 Subject:</b> <span style='color: {a['subject_color']};'>{a['subject_name']}</span>
                    </p>
                    <p style='margin: 5px 0;'><b>📌 Title:</b> {a['title']}</p>
                    <p style='margin: 5px 0;'><b>📝 Description:</b> {a['description'] or 'N/A'}</p>
                    <p style='margin: 5px 0;'>
                        <b>📅 Due Date:</b> {a['due_date']} | 
                        <b>Status:</b> <span style='color: {status_color};'>{emoji} {a['status']}</span> | 
                        <b>Priority:</b> <span style='color: {priority_color};'>⚠ {a['priority']}</span>
                    </p>
                </div>
                """
            
            self.assignments_output.setHtml(html)
            
        except Exception as e:
            self.assignments_output.setText(f"❌ ERROR: {e}")

    def mark_assignment_complete(self):
        try:
            assignment_id = self.mark_complete_input.text().strip()
            
            if not assignment_id:
                self.assignments_output.setText("❌ ERROR: Enter an assignment ID.")
                return
            
            assignment_id = int(assignment_id)
            update_assignment_status(assignment_id, 'completed')
            
            self.assignments_output.setText(f"✔ Assignment {assignment_id} marked as completed!")
            self.mark_complete_input.clear()
            
            # Actualizar lista
            self.show_assignments()
            
        except ValueError:
            self.assignments_output.setText("❌ ERROR: Invalid ID format.")
        except Exception as e:
            self.assignments_output.setText(f"❌ ERROR: {e}")

    def delete_assignment_by_id(self):
        try:
            assignment_id = self.mark_complete_input.text().strip()
            
            if not assignment_id:
                self.assignments_output.setText("❌ ERROR: Enter an assignment ID.")
                return
            
            assignment_id = int(assignment_id)
            delete_assignment(assignment_id)
            
            self.assignments_output.setText(f"✔ Assignment {assignment_id} deleted!")
            self.mark_complete_input.clear()
            
            # Actualizar lista
            self.show_assignments()
            
        except ValueError:
            self.assignments_output.setText("ERROR: Invalid ID format.")
        except Exception as e:
            self.assignments_output.setText(f"❌ ERROR: {e}")


# ==================== RUN APP ====================

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec_())
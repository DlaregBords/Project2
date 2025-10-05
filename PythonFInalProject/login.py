from PyQt5.QtWidgets import (
    QWidget, QLabel, QLineEdit,
    QPushButton, QVBoxLayout, QHBoxLayout, QMessageBox, QFrame, QGraphicsOpacityEffect
)
from PyQt5.QtGui import QPixmap
from PyQt5.QtCore import Qt
from registration import RegistrationPage
from admin_dashboard import AdminDashboard
from patient.patient_pov import PatientPOV  # Import from patient directory
from core.data_manager import DataManager

class LoginPage(QWidget):
    def __init__(self):
        print("LoginPage __init__ started")
        super().__init__()
        self.data_manager = DataManager()
        # Set a larger default window size for better appearance
        self.setWindowTitle("Gigi Den Care - Login")
        self.resize(450, 500)
        self.setMinimumSize(450, 500)

        # Load stylesheet
        try:
            with open("styles/loginpage_style.qss", "r") as f:
                self.setStyleSheet(f.read())
        except Exception as e:
            print(f"Failed to load loginpage_style.qss: {e}")

        # Main layout
        main_layout = QVBoxLayout()
        main_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # Floating form card
        form_card = QFrame()
        form_card.setObjectName("formCard")
        form_layout = QVBoxLayout()
        form_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # Logo + Title row
        row_layout = QHBoxLayout()
        row_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        logo = QLabel()
        pixmap = QPixmap("assets/logo.png")
        if not pixmap.isNull():
            pixmap = pixmap.scaled(
                90, 90,
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation
            )
            logo.setPixmap(pixmap)
            opacity_effect = QGraphicsOpacityEffect()
            opacity_effect.setOpacity(0.6)
            logo.setGraphicsEffect(opacity_effect)
        logo.setAlignment(Qt.AlignmentFlag.AlignCenter)
        logo.setObjectName("logo")

        title = QLabel("Gigi Den Care")
        title.setObjectName("title")
        title.setAlignment(Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft)

        row_layout.addWidget(logo)
        row_layout.addSpacing(10)
        row_layout.addWidget(title, alignment=Qt.AlignmentFlag.AlignVCenter)

        # Email input
        self.email_input = QLineEdit()
        self.email_input.setPlaceholderText("Email")

        # Password input
        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText("Password")
        self.password_input.setEchoMode(QLineEdit.EchoMode.Password)

        # Login button
        login_btn = QPushButton("Login")
        login_btn.clicked.connect(self.handle_login)

        # Register link
        register_btn = QPushButton("Register")
        register_btn.setObjectName("registerBtn")
        register_btn.clicked.connect(self.handle_register)

        # Add widgets to form layout
        form_layout.addLayout(row_layout)
        form_layout.addSpacing(20)
        form_layout.addWidget(self.email_input)
        form_layout.addWidget(self.password_input)
        form_layout.addSpacing(10)
        form_layout.addWidget(login_btn)
        form_layout.addWidget(register_btn)

        form_card.setLayout(form_layout)

        # Add to main layout
        main_layout.addWidget(form_card)
        self.setLayout(main_layout)

        self.registration_window = None
        self.admin_dashboard_window = None
        self.patient_window = None
        print("LoginPage __init__ finished")

    def handle_login(self):
        email = self.email_input.text().strip()
        password = self.password_input.text().strip()

        user = self.data_manager.authenticate_user(email, password)
        if user:
            if user['role'] == 'admin':
                if self.admin_dashboard_window is None:
                    self.admin_dashboard_window = AdminDashboard(login_window=self)
                self.admin_dashboard_window.show()
                self.hide()
            elif user['role'] == 'patient':
                patient_info = self.data_manager.get_patient_by_user_id(user['id'])
                if patient_info:
                    patient_id = patient_info['id']
                    patient_name = patient_info['name']
                else:
                    patient_id = None
                    patient_name = "Patient"
                if self.patient_window is None:
                    from patient.patient_pov import PatientPOV
                    self.patient_window = PatientPOV(patient_id=patient_id, patient_name=patient_name, login_window=self)
                self.patient_window.show()
                self.hide()
            else:
                QMessageBox.warning(self, "Error", "Unknown user role.")
        else:
            QMessageBox.warning(self, "Error", "Invalid email or password.")

    def handle_register(self):
        if self.registration_window is None:
            self.registration_window = RegistrationPage(login_window=self)
        self.registration_window.show()
        self.hide()

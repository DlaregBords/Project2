import sys
from PyQt5.QtWidgets import (
    QApplication, QWidget, QLabel, QLineEdit,
    QPushButton, QVBoxLayout, QHBoxLayout, QMessageBox, QFrame
)
from PyQt5.QtCore import Qt
from core.data_manager import DataManager

class RegistrationPage(QWidget):
    def __init__(self, login_window=None):
        super().__init__()
        self.login_window = login_window
        self.data_manager = DataManager()
        self.setWindowTitle("Gigi Den Care - Register")
        self.setFixedSize(400, 500)

        # Load stylesheet
        with open("styles/register_style.qss", "r") as f:
            self.setStyleSheet(f.read())

        main_layout = QVBoxLayout()
        main_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        form_card = QFrame()
        form_card.setObjectName("formCard")
        form_layout = QVBoxLayout()
        form_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        title = QLabel("Register Account")
        title.setObjectName("title")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("Full Name")

        self.email_input = QLineEdit()
        self.email_input.setPlaceholderText("Email")

        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText("Password")
        self.password_input.setEchoMode(QLineEdit.EchoMode.Password)

        self.confirm_password_input = QLineEdit()
        self.confirm_password_input.setPlaceholderText("Confirm Password")
        self.confirm_password_input.setEchoMode(QLineEdit.EchoMode.Password)

        register_btn = QPushButton("Register")
        register_btn.clicked.connect(self.handle_register)

        back_btn = QPushButton("Back to Login")
        back_btn.setObjectName("backBtn")
        back_btn.clicked.connect(self.handle_back)

        form_layout.addWidget(title)
        form_layout.addSpacing(20)
        form_layout.addWidget(self.name_input)
        form_layout.addWidget(self.email_input)
        form_layout.addWidget(self.password_input)
        form_layout.addWidget(self.confirm_password_input)
        form_layout.addSpacing(10)
        form_layout.addWidget(register_btn)
        form_layout.addWidget(back_btn)

        form_card.setLayout(form_layout)
        main_layout.addWidget(form_card)
        self.setLayout(main_layout)

    def handle_register(self):
        name = self.name_input.text().strip()
        email = self.email_input.text().strip()
        password = self.password_input.text()
        confirm_password = self.confirm_password_input.text()

        if not name or not email or not password or not confirm_password:
            QMessageBox.warning(self, "Error", "All fields are required.")
            return
        if password != confirm_password:
            QMessageBox.warning(self, "Error", "Passwords do not match.")
            return
        # Register user in database
        success, message = self.data_manager.create_user(name, email, password, role='patient')
        if success:
            QMessageBox.information(self, "Success", message)
            self.close()
            if self.login_window:
                self.login_window.show()
        else:
            QMessageBox.warning(self, "Error", message)

    def handle_back(self):
        self.close()
        if self.login_window:
            self.login_window.show()

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = RegistrationPage()
    window.show()
    sys.exit(app.exec())
from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QComboBox, QDateEdit, QTimeEdit, QTextEdit, QPushButton,
    QMessageBox, QFrame
)
from PyQt5.QtCore import QDate, QTime
from PyQt5.QtGui import QFont
import os
from core.data_manager import DataManager

class BookingPage(QWidget):
    def __init__(self, patient_id=None, parent=None):
        super().__init__(parent)
        self.patient_id = patient_id
        self.data_manager = DataManager()
        self.setObjectName("BookingPage")
        # Load QSS robustly
        try:
            qss_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "booking.qss")
            if os.path.exists(qss_path):
                with open(qss_path, "r", encoding="utf-8") as f:
                    self.setStyleSheet(f.read())
        except Exception:
            pass
        main_layout = QHBoxLayout(self)
        main_layout.setContentsMargins(20, 20, 20, 20)
        main_layout.setSpacing(20)

        # LEFT FORM
        form_card = QFrame()
        form_card.setObjectName("Card")
        form_layout = QVBoxLayout(form_card)

        title = QLabel("📅 Schedule Your Appointment")
        title.setFont(QFont("Arial", 14, QFont.Weight.Bold))
        form_layout.addWidget(title)

        # Appointment type
        self.type_combo = QComboBox()
        self.type_combo.addItems([
            "Select appointment type", "General Checkup", "Cleaning",
            "Tooth Extraction", "Braces Consultation", "Root Canal", "Pediatric Care"
        ])
        form_layout.addWidget(QLabel("Appointment Type"))
        form_layout.addWidget(self.type_combo)

        # Select doctor
        self.doctor_combo = QComboBox()
        form_layout.addWidget(QLabel("Select Doctor"))
        form_layout.addWidget(self.doctor_combo)

        # Date
        self.date_edit = QDateEdit()
        self.date_edit.setCalendarPopup(True)
        self.date_edit.setDate(QDate.currentDate())
        form_layout.addWidget(QLabel("Preferred Date"))
        form_layout.addWidget(self.date_edit)

        # Time
        self.time_edit = QTimeEdit()
        self.time_edit.setTime(QTime.currentTime())
        form_layout.addWidget(QLabel("Preferred Time"))
        form_layout.addWidget(self.time_edit)

        # Reason
        self.reason_edit = QTextEdit()
        self.reason_edit.setPlaceholderText("Brief description of your concern")
        form_layout.addWidget(QLabel("Reason for Visit (Optional)"))
        form_layout.addWidget(self.reason_edit)

        # Add submit button
        submit_btn = QPushButton("Book Appointment")
        submit_btn.clicked.connect(self.handle_booking)
        form_layout.addWidget(submit_btn)

        main_layout.addWidget(form_card, 2)

        # RIGHT PANEL
        right_card = QFrame()
        right_card.setObjectName("Card")
        right_layout = QVBoxLayout(right_card)

        doctors_label = QLabel("👩‍⚕️ Available Dental Specialists")
        doctors_label.setFont(QFont("Arial", 14, QFont.Weight.Bold))
        right_layout.addWidget(doctors_label)

        self.doctor_area = QVBoxLayout()
        right_layout.addLayout(self.doctor_area)

        hours_label = QLabel("🕒 Clinic Hours")
        hours_label.setFont(QFont("Arial", 12, QFont.Weight.Bold))
        right_layout.addWidget(hours_label)

        self.hours_info = QLabel(
            "Monday - Friday: 8:00 AM - 6:00 PM\n"
            "Saturday: 9:00 AM - 4:00 PM\n"
            "Sunday: Emergency Only"
        )
        right_layout.addWidget(self.hours_info)

        main_layout.addWidget(right_card, 3)

        self.load_doctors()

    def load_doctors(self):
        self.doctors = [
            {"name": "Dr. Gigi Smith", "specialty": "General Dentistry", "status": "Available"},
            {"name": "Dr. Maria Wilson", "specialty": "Orthodontics", "status": "Available"},
            {"name": "Dr. James Johnson", "specialty": "Oral Surgery", "status": "Busy"},
            {"name": "Dr. Sarah Brown", "specialty": "Endodontics", "status": "Available"},
            {"name": "Dr. David Chen", "specialty": "Periodontics", "status": "Available"},
            {"name": "Dr. Lisa Rodriguez", "specialty": "Pediatric Dentistry", "status": "Available"},
        ]

        self.doctor_combo.clear()
        self.doctor_combo.addItem("Choose doctor")

        for doc in self.doctors:
            card = QFrame()
            card.setObjectName("DoctorCard")
            layout = QHBoxLayout(card)

            name_label = QLabel(f"🦷 {doc['name']} - {doc['specialty']}")
            status_label = QLabel(doc["status"])
            if doc["status"] == "Busy":
                status_label.setStyleSheet("color: gray; font-weight: bold;")
            else:
                status_label.setStyleSheet("color: green; font-weight: bold;")

            layout.addWidget(name_label)
            layout.addStretch()
            layout.addWidget(status_label)

            self.doctor_area.addWidget(card)
            self.doctor_combo.addItem(doc["name"])

    def handle_booking(self):
        if not self.patient_id:
            QMessageBox.warning(self, "Error", "Patient not identified.")
            return
        appt_type = self.type_combo.currentText()
        doctor = self.doctor_combo.currentText() if hasattr(self, 'doctor_combo') else 'Unknown Doctor'
        specialty = self.specialty_combo.currentText() if hasattr(self, 'specialty_combo') else 'N/A'
        date = self.findChild(QDateEdit).date().toString("yyyy-MM-dd") if self.findChild(QDateEdit) else None
        time = self.findChild(QTimeEdit).time().toString("HH:mm:ss") if self.findChild(QTimeEdit) else None
        notes = self.findChild(QTextEdit).toPlainText() if self.findChild(QTextEdit) else None
        if appt_type == "Select appointment type" or not date or not time:
            QMessageBox.warning(self, "Error", "Please fill all required fields.")
            return
        try:
            self.data_manager.create_appointment(
                patient_id=self.patient_id,
                date=date,
                time=time,
                service=appt_type,
                status='pending',
                notes=notes,
                doctor=doctor,
                specialty=specialty
            )
            QMessageBox.information(self, "Success", "Appointment booked!")
        except Exception as e:
            QMessageBox.critical(self, "Booking Error", f"An error occurred while booking: {e}")
        # Optionally clear form or navigate

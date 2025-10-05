import os
from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QFrame, QPushButton,
    QHBoxLayout, QScrollArea, QSizePolicy, QDialog,
    QGridLayout, QDialogButtonBox
)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QIcon, QPixmap
from core.data_manager import DataManager
from datetime import datetime, date, time


class PatientAppointments(QWidget):
    def __init__(self, patient_id=None):
        super().__init__()
        self.patient_id = patient_id
        self.setObjectName("AppointmentsPage")

        # Main root layout
        root_layout = QVBoxLayout(self)
        root_layout.setContentsMargins(0, 0, 0, 0)
        root_layout.setSpacing(0)

        # Header
        header = QFrame()
        header.setObjectName("Header")
        header_layout = QHBoxLayout(header)
        header_layout.setContentsMargins(20, 10, 20, 10)
        title_label = QLabel("Gigi Den Care - Patient Portal")
        title_label.setObjectName("HeaderTitle")
        welcome_label = QLabel("Welcome, John Doe")
        welcome_label.setObjectName("WelcomeLabel")
        header_layout.addWidget(title_label)
        header_layout.addStretch()
        header_layout.addWidget(welcome_label)
        root_layout.addWidget(header)

        # Scroll container for content
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        container = QWidget()
        scroll.setWidget(container)
        main_layout = QVBoxLayout(container)
        main_layout.setSpacing(20)
        main_layout.setContentsMargins(20, 20, 20, 20)

        # Page title
        title = QLabel("My Dental Appointments")
        title.setObjectName("PageTitle")
        subtitle = QLabel("View and manage your upcoming and past dental appointments")
        subtitle.setObjectName("PageSubtitle")
        main_layout.addWidget(title)
        main_layout.addWidget(subtitle)

        # Upcoming Appointments
        upcoming_card = self.create_card("\U0001F4C5 Upcoming Appointments", "Your scheduled appointments")
        upcoming_container = QWidget()
        upcoming_layout = QVBoxLayout(upcoming_container)
        upcoming_layout.setSpacing(12)
        upcoming_layout.setContentsMargins(0, 10, 0, 0)
        self.upcoming_appts = self.get_upcoming_appointments()
        for appt in self.upcoming_appts:
            item_frame = self.add_appointment_item(appt, is_upcoming=True)
            upcoming_layout.addWidget(item_frame)
        if not self.upcoming_appts:
            no_appts = QLabel("No upcoming appointments.")
            no_appts.setObjectName("PageSubtitle")
            upcoming_layout.addWidget(no_appts)
        upcoming_card.layout().addWidget(upcoming_container)
        main_layout.addWidget(upcoming_card)

        # Past Appointments
        past_card = self.create_card("\U0001F551 Past Appointments", "Your appointment history")
        past_container = QWidget()
        past_layout = QVBoxLayout(past_container)
        past_layout.setSpacing(12)
        past_layout.setContentsMargins(0, 10, 0, 0)
        self.past_appts = self.get_past_appointments()
        for appt in self.past_appts:
            item_frame = self.add_appointment_item(appt, is_upcoming=False)
            past_layout.addWidget(item_frame)
        if not self.past_appts:
            no_appts = QLabel("No past appointments.")
            no_appts.setObjectName("PageSubtitle")
            past_layout.addWidget(no_appts)
        past_card.layout().addWidget(past_container)
        main_layout.addWidget(past_card)

        # CTA section
        cta_card = QFrame()
        cta_card.setObjectName("CTASection")
        cta_layout = QHBoxLayout(cta_card)
        cta_layout.setContentsMargins(20, 18, 20, 18)
        cta_label = QLabel("Need to schedule another appointment?\nBook your next visit with just a few clicks")
        cta_label.setObjectName("CTAText")
        book_btn = QPushButton("Book Now")
        book_btn.setObjectName("BookNowBtn")
        cta_layout.addWidget(cta_label)
        cta_layout.addStretch()
        cta_layout.addWidget(book_btn)
        main_layout.addWidget(cta_card)

        # Contact section
        contact_card = QFrame()
        contact_card.setObjectName("ContactSection")
        contact_layout = QVBoxLayout(contact_card)
        contact_layout.setContentsMargins(20, 14, 20, 14)
        contact_label = QLabel("\U0001F4DE Need to reschedule or have questions?\nCall us at (555) 123-CARE or email info@clinic.com")
        contact_label.setObjectName("ContactText")
        contact_layout.addWidget(contact_label)
        main_layout.addWidget(contact_card)

        root_layout.addWidget(scroll)

        # Load styles
        self.apply_styles()

    def create_card(self, title, subtitle=None):
        card = QFrame()
        card.setObjectName("Card")
        layout = QVBoxLayout(card)
        layout.setContentsMargins(20, 20, 20, 15)
        layout.setSpacing(8)

        title_label = QLabel(title)
        title_label.setObjectName("CardTitle")
        layout.addWidget(title_label)

        if subtitle:
            subtitle_label = QLabel(subtitle)
            subtitle_label.setObjectName("CardSubtitle")
            layout.addWidget(subtitle_label)

        return card

    def add_appointment_item(self, appt, is_upcoming):
        frame = QFrame()
        frame.setObjectName("AppointmentItem")
        frame.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)

        layout = QHBoxLayout(frame)
        layout.setContentsMargins(16, 12, 16, 12)
        layout.setSpacing(16)

        # Left avatar (person icon, adjusted for comfort: larger size, centered)
        avatar_frame = QFrame()
        avatar_frame.setObjectName(f"Avatar_{appt['status'].capitalize()}")
        avatar_frame.setFixedSize(48, 48)  # Larger for comfort (was 40px)
        avatar_frame.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Fixed)
        avatar_layout = QVBoxLayout(avatar_frame)
        avatar_layout.setContentsMargins(0, 0, 0, 0)
        avatar_layout.setSpacing(0)
        avatar_icon = QLabel()
        avatar_icon.setText("\U0001F464")  # Person icon
        avatar_icon.setAlignment(Qt.AlignCenter)
        avatar_icon.setStyleSheet("font-size: 24px;")  # Larger emoji for better visibility
        avatar_layout.addWidget(avatar_icon)

        # Info section (with extra left margin for avatar comfort)
        info_layout = QVBoxLayout()
        info_layout.setSpacing(2)
        info_layout.setContentsMargins(12, 0, 0, 0)  # Adjusted left margin for breathing room
        lbl_procedure = QLabel(appt['service'])
        lbl_procedure.setObjectName("ApptTitle")
        lbl_doctor = QLabel(f"with {appt.get('doctor', 'Unknown Doctor')}")
        lbl_doctor.setObjectName("ApptDoctor")
        lbl_specialty = QLabel(appt.get('specialty', 'N/A'))
        lbl_specialty.setObjectName("ApptSpecialty")
        lbl_meta = QLabel(f"{appt['date'].strftime('%m/%d/%Y')} {appt['time'].strftime('%I:%M %p')}")
        lbl_meta.setObjectName("ApptMeta")
        info_layout.addWidget(lbl_procedure)
        info_layout.addWidget(lbl_doctor)
        info_layout.addWidget(lbl_specialty)
        info_layout.addWidget(lbl_meta)

        # Right status and buttons
        right_layout = QVBoxLayout()
        right_layout.setSpacing(8)
        right_layout.setAlignment(Qt.AlignTop)
        lbl_status = QLabel(appt['status'].capitalize())
        lbl_status.setObjectName(f"Status_{appt['status'].capitalize()}")
        lbl_status.setAlignment(Qt.AlignRight)

        btn_row = QHBoxLayout()
        btn_row.setSpacing(8)
        btn_details = QPushButton("Details")
        btn_details.setObjectName("DetailsBtn")
        btn_details.clicked.connect(lambda: self.show_details(appt))
        btn_row.addWidget(btn_details)

        if is_upcoming:
            btn_cancel = QPushButton("Cancel")
            btn_cancel.setObjectName("CancelBtn")
            btn_row.addWidget(btn_cancel)

        right_layout.addWidget(lbl_status)
        right_layout.addLayout(btn_row)

        layout.addWidget(avatar_frame)
        layout.addLayout(info_layout, stretch=1)
        layout.addLayout(right_layout)

        frame.adjustSize()
        frame.setMinimumHeight(100)

        return frame

    def show_details(self, appt):
        dialog = QDialog(self)
        dialog.setObjectName("DetailsDialog")
        dialog.setWindowTitle("Appointment Details")
        dialog.setModal(True)

        layout = QVBoxLayout(dialog)
        layout.setSpacing(10)
        layout.setContentsMargins(20, 20, 20, 20)

        # Title and subtitle
        title = QLabel("Appointment Details")
        title.setObjectName("DialogTitle")
        subtitle = QLabel("Complete information about your appointment")
        subtitle.setObjectName("DialogSubtitle")
        layout.addWidget(title)
        layout.addWidget(subtitle)

        # Grid for details
        grid = QGridLayout()
        grid.setColumnStretch(1, 1)
        grid.setSpacing(8)

        labels = [
            ("Date & Time", f"{appt['date'].strftime('%m/%d/%Y')} at {appt['time'].strftime('%I:%M %p')}") if isinstance(appt['date'], (object,)) else ("Date & Time", f"{appt['date']} at {appt['time']}") ,
            ("Doctor", appt.get('doctor', 'Unknown Doctor')),
            ("Specialty", appt.get('specialty', 'N/A')),
            ("Status", appt['status'].capitalize())
        ]
        for row, (key, value) in enumerate(labels):
            key_label = QLabel(key)
            key_label.setObjectName("DetailKey")
            value_label = QLabel(value)
            value_label.setObjectName("DetailValue")
            if key == "Status":
                value_label.setObjectName(f"Status_{appt['status'].capitalize()}")
            grid.addWidget(key_label, row, 0)
            grid.addWidget(value_label, row, 1)

        layout.addLayout(grid)

        # Notes
        notes_title = QLabel("Notes")
        notes_title.setObjectName("DetailKey")
        notes_value = QLabel(appt.get('notes', 'No notes available'))
        notes_value.setObjectName("NotesValue")
        notes_value.setWordWrap(True)
        layout.addWidget(notes_title)
        layout.addWidget(notes_value)

        # Close button
        button_box = QDialogButtonBox(QDialogButtonBox.Close)
        button_box.rejected.connect(dialog.reject)
        layout.addWidget(button_box)

        dialog.exec_()

    def apply_styles(self):
        base_path = os.path.dirname(__file__)
        try:
            with open(os.path.join(base_path, "patient_appointments.qss"), "r", encoding="utf-8") as f:
                self.setStyleSheet(f.read())
        except Exception as e:
            print("Failed to load patient_appointments.qss:", e)

    def get_appointments_from_db(self):
        if not self.patient_id:
            return []
        dm = DataManager()
        appts = dm.get_appointments_by_patient(self.patient_id)
        # Map DB fields to expected format
        mapped = []
        for appt in appts:
            # Parse date and time fields
            appt_date = appt['date'] if isinstance(appt['date'], date) else datetime.strptime(str(appt['date']), '%Y-%m-%d').date()
            appt_time = appt['time'] if isinstance(appt['time'], time) else datetime.strptime(str(appt['time']), '%H:%M:%S').time()
            mapped.append({
                'service': appt.get('service', appt.get('procedure', 'Dental Service')),
                'doctor': appt.get('doctor', 'Unknown Doctor'),
                'specialty': appt.get('specialty', 'N/A'),
                'date': appt_date,
                'time': appt_time,
                'status': appt.get('status', 'pending'),
                'notes': appt.get('notes', ''),
            })
        return mapped

    def get_upcoming_appointments(self):
        appts = self.get_appointments_from_db()
        today = datetime(2025, 10, 5).date()  # Use current date context
        upcoming = [a for a in appts if a['date'] >= today]
        if not upcoming:
            # Dummy fallback
            return [
                {
                    'service': 'Dental Cleaning',
                    'doctor': 'Dr. Gigi Smith',
                    'specialty': 'General Dentistry',
                    'date': datetime(2025, 10, 10).date(),
                    'time': time(10, 30),
                    'status': 'confirmed',
                    'notes': 'Routine cleaning.'
                },
                {
                    'service': 'Root Canal',
                    'doctor': 'Dr. Sarah Brown',
                    'specialty': 'Endodontics',
                    'date': datetime(2025, 10, 15).date(),
                    'time': time(14, 0),
                    'status': 'pending',
                    'notes': 'Root canal for tooth #12.'
                }
            ]
        return upcoming

    def get_past_appointments(self):
        appts = self.get_appointments_from_db()
        today = datetime(2025, 10, 5).date()  # Use current date context
        past = [a for a in appts if a['date'] < today]
        if not past:
            return [
                {
                    'service': 'Orthodontic Consultation',
                    'doctor': 'Dr. Maria Wilson',
                    'specialty': 'Orthodontics',
                    'date': datetime(2025, 9, 10).date(),
                    'time': time(9, 0),
                    'status': 'completed',
                    'notes': 'Consultation for braces.'
                },
                {
                    'service': 'Tooth Extraction',
                    'doctor': 'Dr. James Johnson',
                    'specialty': 'Oral Surgery',
                    'date': datetime(2025, 9, 5).date(),
                    'time': time(15, 30),
                    'status': 'cancelled',
                    'notes': 'Wisdom tooth extraction.'
                }
            ]
        return past

    def refresh_appointments(self):
        # Clear layouts for upcoming and past appointments
        # Find the containers by object name or keep references in __init__
        # For simplicity, re-initialize the lists and re-populate the UI
        # Remove all widgets from the main layout except header and scroll
        for i in reversed(range(self.layout().count())):
            widget = self.layout().itemAt(i).widget()
            if widget and widget.objectName() != "Header":
                widget.deleteLater()
        # Rebuild the scroll and content
        # ...existing code for scroll, container, and main_layout...
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        container = QWidget()
        scroll.setWidget(container)
        main_layout = QVBoxLayout(container)
        main_layout.setSpacing(20)
        main_layout.setContentsMargins(20, 20, 20, 20)
        # Page title
        title = QLabel("My Dental Appointments")
        title.setObjectName("PageTitle")
        subtitle = QLabel("View and manage your upcoming and past dental appointments")
        subtitle.setObjectName("PageSubtitle")
        main_layout.addWidget(title)
        main_layout.addWidget(subtitle)
        # Upcoming Appointments
        upcoming_card = self.create_card("\U0001F4C5 Upcoming Appointments", "Your scheduled appointments")
        upcoming_container = QWidget()
        upcoming_layout = QVBoxLayout(upcoming_container)
        upcoming_layout.setSpacing(12)
        upcoming_layout.setContentsMargins(0, 10, 0, 0)
        self.upcoming_appts = self.get_upcoming_appointments()
        for appt in self.upcoming_appts:
            item_frame = self.add_appointment_item(appt, is_upcoming=True)
            upcoming_layout.addWidget(item_frame)
        if not self.upcoming_appts:
            no_appts = QLabel("No upcoming appointments.")
            no_appts.setObjectName("PageSubtitle")
            upcoming_layout.addWidget(no_appts)
        upcoming_card.layout().addWidget(upcoming_container)
        main_layout.addWidget(upcoming_card)
        # Past Appointments
        past_card = self.create_card("\U0001F551 Past Appointments", "Your appointment history")
        past_container = QWidget()
        past_layout = QVBoxLayout(past_container)
        past_layout.setSpacing(12)
        past_layout.setContentsMargins(0, 10, 0, 0)
        self.past_appts = self.get_past_appointments()
        for appt in self.past_appts:
            item_frame = self.add_appointment_item(appt, is_upcoming=False)
            past_layout.addWidget(item_frame)
        if not self.past_appts:
            no_appts = QLabel("No past appointments.")
            no_appts.setObjectName("PageSubtitle")
            past_layout.addWidget(no_appts)
        past_card.layout().addWidget(past_container)
        main_layout.addWidget(past_card)
        # CTA section
        cta_card = QFrame()
        cta_card.setObjectName("CTASection")
        cta_layout = QHBoxLayout(cta_card)
        cta_layout.setContentsMargins(20, 18, 20, 18)
        cta_label = QLabel("Need to schedule another appointment?\nBook your next visit with just a few clicks")
        cta_label.setObjectName("CTAText")
        book_btn = QPushButton("Book Now")
        book_btn.setObjectName("BookNowBtn")
        cta_layout.addWidget(cta_label)
        cta_layout.addStretch()
        cta_layout.addWidget(book_btn)
        main_layout.addWidget(cta_card)
        # Contact section
        contact_card = QFrame()
        contact_card.setObjectName("ContactSection")
        contact_layout = QVBoxLayout(contact_card)
        contact_layout.setContentsMargins(20, 14, 20, 14)
        contact_label = QLabel("\U0001F4DE Need to reschedule or have questions?\nCall us at (555) 123-CARE or email info@clinic.com")
        contact_label.setObjectName("ContactText")
        contact_layout.addWidget(contact_label)
        main_layout.addWidget(contact_card)
        self.layout().addWidget(scroll)
        self.apply_styles()

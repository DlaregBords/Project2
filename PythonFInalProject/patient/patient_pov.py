import os
import sys
from PyQt5.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QScrollArea, QFrame, QListWidget, QListWidgetItem,
    QSizePolicy, QStackedWidget, QSpacerItem
)
from PyQt5.QtCore import Qt
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
import matplotlib.pyplot as plt

# === IMPORT PAGES ===
try:
    from patient.booking_page import BookingPage
except Exception:
    from PyQt5.QtWidgets import QVBoxLayout
    class BookingPage(QWidget):
        def __init__(self, *args, **kwargs):
            super().__init__(*args, **kwargs)
            self.setObjectName("BookingPage")
            layout = QVBoxLayout(self)
            layout.addWidget(QLabel("Booking Page Placeholder"))

try:
    from patient.patient_appointments import PatientAppointments
except Exception:
    class PatientAppointments(QWidget):
        def __init__(self, *args, **kwargs):
            super().__init__(*args, **kwargs)
            self.setObjectName("AppointmentsPage")
            layout = QVBoxLayout(self)
            layout.addWidget(QLabel("Appointments Page Placeholder"))

try:
    from patient.bill import Bill
except Exception:
    class Bill(QWidget):
        def __init__(self, *args, **kwargs):
            super().__init__(*args, **kwargs)
            self.setObjectName("BillPage")
            layout = QVBoxLayout(self)
            layout.addWidget(QLabel("Bills Page Placeholder"))

try:
    from patient.alerts import Alerts
except Exception:
    class Alerts(QWidget):
        def __init__(self, *args, **kwargs):
            super().__init__(*args, **kwargs)
            self.setObjectName("AlertsPage")
            layout = QVBoxLayout(self)
            layout.addWidget(QLabel("Alerts Page Placeholder"))

# === DASHBOARD PAGE (content only, no header) ===
class PatientDashboard(QWidget):
    def __init__(self, switch_page_callback, username="Patient"):
        super().__init__()
        self.setObjectName("DashboardPage")
        self.switch_page_callback = switch_page_callback
        # Load QSS for dashboard
        try:
            qss_path = os.path.join(os.path.dirname(__file__), "dashboard.qss")
            if os.path.exists(qss_path):
                with open(qss_path, "r", encoding="utf-8") as f:
                    self.setStyleSheet(f.read())
        except Exception:
            pass
        # === MAIN CONTENT ===
        # Scrollable container
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        container = QWidget()
        scroll.setWidget(container)
        main_layout = QVBoxLayout(container)
        main_layout.setSpacing(20)
        main_layout.setContentsMargins(20, 20, 20, 20)

        # ===== WELCOME CARD =====
        welcome_card = QFrame()
        welcome_card.setObjectName("WelcomeCard")
        wc_layout = QVBoxLayout(welcome_card)

        title = QLabel("Welcome back, John Doe! 👋")
        title.setObjectName("WelcomeTitle")
        subtitle = QLabel("How are you feeling today?")
        subtitle.setObjectName("WelcomeSubtitle")

        wc_layout.addWidget(title)
        wc_layout.addWidget(subtitle)
        main_layout.addWidget(welcome_card)

        # ===== QUICK ACTION CARDS =====
        quick_actions = QHBoxLayout()
        quick_actions.addWidget(self.create_action_card("📅 Book Appointment", lambda: self.switch_page_callback("booking")))
        quick_actions.addWidget(self.create_action_card("🦷 My Appointments", lambda: self.switch_page_callback("appointments")))
        quick_actions.addWidget(self.create_action_card("💳 My Bills", lambda: self.switch_page_callback("bills")))
        quick_actions.addWidget(self.create_action_card("🔔 Alerts", lambda: self.switch_page_callback("alerts")))  # New: Alerts action card
        quick_actions.addWidget(self.create_action_card("📞 Contact Us"))
        main_layout.addLayout(quick_actions)

        # ===== UPCOMING APPOINTMENTS =====
        upcoming_card = self.create_card("Upcoming Appointments")
        upcoming_list = QListWidget()
        upcoming_list.setMinimumHeight(140)
        for text, status in [
            ("Dental Cleaning - Oct 5, 2025", "Confirmed"),
            ("Check-up - Oct 10, 2025", "Pending")
        ]:
            item = QListWidgetItem()
            widget = self.create_status_item(text, status)
            item.setSizeHint(widget.sizeHint())
            upcoming_list.addItem(item)
            upcoming_list.setItemWidget(item, widget)
        upcoming_card.layout().addWidget(upcoming_list)
        main_layout.addWidget(upcoming_card)

        # ===== RECENT BILLS =====
        bills_card = self.create_card("Recent Bills")
        bills_list = QListWidget()
        bills_list.setMinimumHeight(140)
        for text, status in [
            ("₱1500", "Paid"),
            ("₱2500", "Unpaid")
        ]:
            item = QListWidgetItem()
            widget = self.create_status_item(text, status)
            item.setSizeHint(widget.sizeHint())
            bills_list.addItem(item)
            bills_list.setItemWidget(item, widget)
        bills_card.layout().addWidget(bills_list)
        main_layout.addWidget(bills_card)

        # ===== GRAPHS SECTION =====
        graphs_layout = QHBoxLayout()
        graphs_layout.addWidget(self.create_graph_card("My Dental Health Tracking", [1, 2, 3, 4], [80, 85, 90, 95], "line"))
        graphs_layout.addWidget(self.create_graph_card("My Spending Overview", ["Jan", "Feb", "Mar"], [1500, 2000, 2500], "bar"))
        main_layout.addLayout(graphs_layout)

        # ===== NOTIFICATIONS =====
        notif_card = self.create_card("Recent Notifications")
        notif_list = QListWidget()
        notif_list.addItem(QListWidgetItem("🔔 Reminder: Your appointment on Oct 5 is confirmed."))
        notif_list.addItem(QListWidgetItem("⚠️ Bill of ₱2500 is still unpaid."))
        notif_list.addItem(QListWidgetItem("🎉 Promo: 10% off for October bookings!"))
        notif_card.layout().addWidget(notif_list)
        main_layout.addWidget(notif_card)

        # ===== EMERGENCY CONTACT =====
        emergency_card = QFrame()
        emergency_card.setObjectName("EmergencyCard")
        e_layout = QVBoxLayout(emergency_card)
        emergency_title = QLabel("🚨 Emergency Contact")
        emergency_title.setObjectName("EmergencyTitle")
        emergency_label = QLabel("Call (555) 911-HELP for urgent medical assistance")
        emergency_label.setObjectName("EmergencyLabel")

        e_layout.addWidget(emergency_title)
        e_layout.addWidget(emergency_label)
        main_layout.addWidget(emergency_card)

        # Root layout
        root_layout = QVBoxLayout(self)
        root_layout.setContentsMargins(0, 0, 0, 0)
        root_layout.setSpacing(0)
        root_layout.addWidget(scroll)

    def create_card(self, title, subtitle=None):
        card = QFrame()
        card.setObjectName("Card")
        layout = QVBoxLayout(card)

        title_label = QLabel(title)
        title_label.setObjectName("CardTitle")
        layout.addWidget(title_label)

        if subtitle:
            subtitle_label = QLabel(subtitle)
            subtitle_label.setObjectName("CardSubtitle")
            layout.addWidget(subtitle_label)

        return card

    def create_action_card(self, text, callback=None):
        card = QFrame()
        card.setObjectName("ActionCard")
        layout = QVBoxLayout(card)
        btn = QPushButton(text)
        btn.setObjectName("ActionBtn")
        if callback:
            btn.clicked.connect(callback)
        layout.addWidget(btn, alignment=Qt.AlignmentFlag.AlignCenter)
        return card

    def create_status_item(self, text, status):
        widget = QFrame()
        widget.setObjectName("StatusItem")
        layout = QHBoxLayout(widget)
        layout.setContentsMargins(12, 6, 12, 6)
        layout.setSpacing(10)

        lbl_text = QLabel(text)
        lbl_text.setObjectName("StatusText")

        lbl_status = QLabel(status)
        lbl_status.setMinimumWidth(80)
        lbl_status.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)

        if status.lower() == "confirmed":
            lbl_status.setObjectName("StatusConfirmed")
        elif status.lower() == "pending":
            lbl_status.setObjectName("StatusPending")
        elif status.lower() == "paid":
            lbl_status.setObjectName("StatusPaid")
        elif status.lower() == "unpaid":
            lbl_status.setObjectName("StatusUnpaid")

        layout.addWidget(lbl_text, stretch=2)
        layout.addWidget(lbl_status, stretch=1)

        widget.setMinimumHeight(36)
        return widget

    def create_graph_card(self, title, x, y, graph_type="line"):
        card = self.create_card(title)
        fig, ax = plt.subplots(figsize=(5, 3))
        if graph_type == "line":
            ax.plot(x, y, marker="o", color="#2980b9")
        else:
            ax.bar(x, y, color="#5dade2")
        ax.set_title(title, fontsize=10)
        fig.tight_layout()
        canvas = FigureCanvas(fig)
        canvas.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        canvas.setMinimumHeight(300)
        card.layout().addWidget(canvas)
        return card

# === MAIN WINDOW ===
class PatientPOV(QWidget):
    def __init__(self, patient_id=None, patient_name="Patient", login_window=None, user_id=None):
        super().__init__()
        self.patient_id = patient_id
        self.patient_name = patient_name
        self.login_window = login_window
        self.user_id = user_id
        self.setWindowTitle("Gigi Den Care - Patient Portal")
        # Use controlled size instead of showMaximized
        self.setMinimumSize(800, 600)
        self.resize(1200, 800)

        # Load and apply stylesheet
        qss_path = os.path.join(os.path.dirname(__file__), "AppointmentsPage.qss")  # Use your provided qss
        if os.path.exists(qss_path):
            with open(qss_path, "r", encoding="utf-8") as f:
                self.setStyleSheet(f.read())

        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        # === Persistent Header Bar ===
        header_bar = QFrame()
        header_bar.setObjectName("Header")
        header_layout = QHBoxLayout(header_bar)
        header_layout.setContentsMargins(18, 8, 18, 8)
        header_layout.setSpacing(12)
        app_name = QLabel("Gigi Den Care")
        app_name.setObjectName("HeaderTitle")
        header_layout.addWidget(app_name)
        header_layout.addStretch()
        self.welcome_label = QLabel(f"Welcome back, {self.patient_name}! 👋")
        self.welcome_label.setObjectName("WelcomeLabel")
        header_layout.addWidget(self.welcome_label)
        logout_btn = QPushButton("Logout")
        logout_btn.setObjectName("LogoutBtn")
        logout_btn.clicked.connect(self.handle_logout)
        header_layout.addWidget(logout_btn)
        main_layout.addWidget(header_bar)
        # === Stacked Pages ===
        self.stacked = QStackedWidget(self)
        main_layout.addWidget(self.stacked, stretch=1)  # Stretch to fill space

        # Dashboard page
        self.dashboard = PatientDashboard(self.switch_page, username=self.patient_name)
        # Booking page
        try:
            from patient.booking_page import BookingPage
            self.booking_page = BookingPage(patient_id=self.patient_id)
        except Exception as e:
            self.booking_page = QWidget()
            layout = QVBoxLayout(self.booking_page)
            layout.addWidget(QLabel(f"Booking Page could not be loaded: {e}"))
        # Appointments page
        try:
            from patient.patient_appointments import PatientAppointments
            self.appointments_page = PatientAppointments(patient_id=self.patient_id)
        except Exception as e:
            self.appointments_page = QWidget()
            layout = QVBoxLayout(self.appointments_page)
            layout.addWidget(QLabel(f"Appointments Page could not be loaded: {e}"))
        # Bills page
        try:
            from patient.bill import Bill
            self.bills_page = Bill(patient_id=self.patient_id)
        except Exception as e:
            self.bills_page = QWidget()
            layout = QVBoxLayout(self.bills_page)
            layout.addWidget(QLabel(f"Bills Page could not be loaded: {e}"))
        # Alerts page
        try:
            from patient.alerts import Alerts
            self.alerts_page = Alerts(user_id=self.user_id)
        except Exception as e:
            self.alerts_page = QWidget()
            layout = QVBoxLayout(self.alerts_page)
            layout.addWidget(QLabel(f"Alerts Page could not be loaded: {e}"))
        # Add pages to stack
        self.stacked.addWidget(self.dashboard)
        self.stacked.addWidget(self.booking_page)
        self.stacked.addWidget(self.appointments_page)
        self.stacked.addWidget(self.bills_page)
        self.stacked.addWidget(self.alerts_page)
        self.page_map = {
            "dashboard": 0,
            "booking": 1,
            "appointments": 2,
            "bills": 3,
            "alerts": 4
        }
        self.stacked.setCurrentIndex(self.page_map["dashboard"])
        # Floating navigation bar
        nav_bar = QFrame()
        nav_bar.setObjectName("FloatingNav")
        nav_bar.setFixedHeight(100)
        nav_layout = QHBoxLayout(nav_bar)
        nav_layout.setContentsMargins(30, 20, 30, 20)
        nav_layout.setSpacing(20)
        btn_home = QPushButton("🏠 Home")
        btn_home.setObjectName("NavBtn")
        btn_home.clicked.connect(lambda: self.switch_page("dashboard"))
        nav_layout.addWidget(btn_home)
        btn_book = QPushButton("📅 Book")
        btn_book.setObjectName("NavBtn")
        btn_book.clicked.connect(lambda: self.switch_page("booking"))
        nav_layout.addWidget(btn_book)
        btn_appt = QPushButton("🦷 Appointments")
        btn_appt.setObjectName("NavBtn")
        btn_appt.clicked.connect(lambda: self.switch_page("appointments"))
        nav_layout.addWidget(btn_appt)
        btn_bills = QPushButton("💳 Bills")
        btn_bills.setObjectName("NavBtn")
        btn_bills.clicked.connect(lambda: self.switch_page("bills"))
        nav_layout.addWidget(btn_bills)
        btn_alerts = QPushButton("🔔 Alerts")
        btn_alerts.setObjectName("NavBtn")
        btn_alerts.clicked.connect(lambda: self.switch_page("alerts"))
        nav_layout.addWidget(btn_alerts)
        main_layout.addWidget(nav_bar)  # Removed spacer, rely on stretch

    def switch_page(self, page_name):
        if page_name in self.page_map:
            if page_name == "appointments" and hasattr(self, "appointments_page"):
                self.appointments_page.refresh_appointments()
            self.stacked.setCurrentIndex(self.page_map[page_name])

    def handle_logout(self):
        self.close()
        if self.login_window:
            self.login_window.show()

if __name__ == "__main__":
    app = QApplication(sys.argv)
    from login import LoginPage
    login_window = LoginPage()
    login_window.show()
    sys.exit(app.exec())
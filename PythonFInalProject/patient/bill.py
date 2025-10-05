import os
from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QFrame, QPushButton,
    QHBoxLayout, QScrollArea, QSizePolicy, QDialog,
    QGridLayout, QDialogButtonBox, QCheckBox, QMessageBox
)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QIcon, QPixmap
from core.data_manager import DataManager


class Bill(QWidget):
    def __init__(self, patient_id=None):
        super().__init__()
        self.patient_id = patient_id
        self.data_manager = DataManager()
        self.setObjectName("BillPage")
        # Load QSS for bill page
        try:
            qss_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "bill.qss")
            if os.path.exists(qss_path):
                with open(qss_path, "r", encoding="utf-8") as f:
                    self.setStyleSheet(f.read())
        except Exception:
            pass

        # Scroll container for content (no header, as it's global now)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        container = QWidget()
        scroll.setWidget(container)
        main_layout = QVBoxLayout(container)
        main_layout.setSpacing(20)
        main_layout.setContentsMargins(20, 20, 20, 20)

        # Page title
        title = QLabel("Dental Bills & Payments")
        title.setObjectName("PageTitle")
        subtitle = QLabel("View your dental bills and payment history")
        subtitle.setObjectName("PageSubtitle")
        main_layout.addWidget(title)
        main_layout.addWidget(subtitle)

        # Fetch bills from DB
        self.bills = self.get_bills()

        # Summary Cards Row
        summary_layout = QHBoxLayout()
        summary_layout.setSpacing(16)
        total_amount = sum(float(b['amount']) for b in self.bills)
        paid_amount = sum(float(b['amount']) for b in self.bills if b['status'] == 'paid')
        outstanding_amount = sum(float(b['amount']) for b in self.bills if b['status'] != 'paid')
        self.total_bills_card = self.create_summary_card(f"₱{total_amount}", f"{len(self.bills)} bills", "Total Bills", "📄")
        self.paid_card = self.create_summary_card(f"₱{paid_amount}", f"{len([b for b in self.bills if b['status']=='paid'])} bills paid", "Paid Amount", "$")
        self.outstanding_card = self.create_summary_card(f"₱{outstanding_amount}", f"{len([b for b in self.bills if b['status']!='paid'])} bills pending", "Outstanding", "🚨")
        summary_layout.addWidget(self.total_bills_card)
        summary_layout.addWidget(self.paid_card)
        summary_layout.addWidget(self.outstanding_card)
        main_layout.addLayout(summary_layout)

        # Outstanding Bills Section
        outstanding_card = self.create_card("🔔 Outstanding Bills", "Bills that require payment")
        outstanding_container = QWidget()
        outstanding_layout = QVBoxLayout(outstanding_container)
        outstanding_layout.setSpacing(12)
        outstanding_layout.setContentsMargins(0, 10, 0, 0)
        for bill in [b for b in self.bills if b['status'] != 'paid']:
            item = self.create_bill_item(bill, can_pay=True)
            outstanding_layout.addWidget(item)
        if not [b for b in self.bills if b['status'] != 'paid']:
            outstanding_layout.addWidget(QLabel("No outstanding bills."))
        outstanding_card.layout().addWidget(outstanding_container)
        main_layout.addWidget(outstanding_card)

        # Paid Bills Section
        paid_card = self.create_card("✅ Paid Bills", "Bills you have already paid")
        paid_container = QWidget()
        paid_layout = QVBoxLayout(paid_container)
        paid_layout.setSpacing(12)
        paid_layout.setContentsMargins(0, 10, 0, 0)
        for bill in [b for b in self.bills if b['status'] == 'paid']:
            item = self.create_bill_item(bill, can_pay=False)
            paid_layout.addWidget(item)
        if not [b for b in self.bills if b['status'] == 'paid']:
            paid_layout.addWidget(QLabel("No paid bills yet."))
        paid_card.layout().addWidget(paid_container)
        main_layout.addWidget(paid_card)

        root_layout = QVBoxLayout(self)
        root_layout.setContentsMargins(0, 0, 0, 0)
        root_layout.setSpacing(0)
        root_layout.addWidget(scroll)

    def get_bills(self):
        if not self.patient_id:
            return []
        return self.data_manager.get_bills_by_patient(self.patient_id)

    def create_summary_card(self, amount, subtitle, title, icon):
        card = QFrame()
        card.setObjectName("SummaryCard")
        layout = QVBoxLayout(card)
        icon_label = QLabel(icon)
        icon_label.setObjectName("SummaryIcon")
        icon_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(icon_label)
        title_label = QLabel(title)
        title_label.setObjectName("SummaryTitle")
        title_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(title_label)
        amount_label = QLabel(str(amount))
        amount_label.setObjectName("SummaryAmount")
        amount_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(amount_label)
        subtitle_label = QLabel(subtitle)
        subtitle_label.setObjectName("SummarySubtitle")
        subtitle_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(subtitle_label)
        return card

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

    def create_bill_item(self, bill, can_pay=False):
        frame = QFrame()
        frame.setObjectName("BillItem")
        layout = QHBoxLayout(frame)
        layout.setContentsMargins(12, 8, 12, 8)
        layout.setSpacing(16)
        lbl_service = QLabel(bill.get('procedure', bill.get('service', 'Dental Service')))
        lbl_service.setObjectName("BillService")
        lbl_amount = QLabel(f"₱{bill['amount']}")
        lbl_amount.setObjectName("BillAmount")
        lbl_status = QLabel(bill['status'].capitalize())
        lbl_status.setObjectName(f"BillStatus_{bill['status'].capitalize()}")
        layout.addWidget(lbl_service)
        layout.addWidget(lbl_amount)
        layout.addWidget(lbl_status)
        if can_pay:
            pay_btn = QPushButton("Mark as Paid")
            pay_btn.setObjectName("PayBtn")
            pay_btn.clicked.connect(lambda: self.mark_bill_paid(bill))
            layout.addWidget(pay_btn)
        return frame

    def mark_bill_paid(self, bill):
        self.data_manager.update_bill_status(bill['id'], 'paid')
        QMessageBox.information(self, "Payment", "Bill marked as paid!")
        self.refresh()

    def refresh(self):
        # Rebuild the UI to reflect updated bills
        self.__init__(self.patient_id)

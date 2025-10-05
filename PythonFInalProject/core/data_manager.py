import pymysql
from pymysql import MySQLError
import sys
from datetime import date

class DataManager:
    def __init__(self, host='localhost', user='root', password='', database='gigi_den_care'):
        self.host = host
        self.user = user
        self.password = password
        self.database = database
        self.conn = None
        self.connect()
        self.create_database()
        self.create_tables()
        self.insert_default_credentials()

    def connect(self):
        try:
            self.conn = pymysql.connect(
                host=self.host,
                user=self.user,
                password=self.password,
                charset='utf8mb4',
                autocommit=False
            )
        except MySQLError as e:
            sys.exit(f"Error connecting to MySQL: {e}")

    def create_database(self):
        with self.conn.cursor() as cursor:
            cursor.execute(f"CREATE DATABASE IF NOT EXISTS {self.database}")
            self.conn.select_db(self.database)

    def create_tables(self):
        with self.conn.cursor() as cursor:
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS users (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    username VARCHAR(50) UNIQUE NOT NULL,
                    password VARCHAR(255) NOT NULL,
                    role VARCHAR(20) NOT NULL
                )
            ''')
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS patients (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    name VARCHAR(100) NOT NULL,
                    dob DATE,
                    gender VARCHAR(10),
                    contact VARCHAR(20),
                    address VARCHAR(255),
                    user_id INT,
                    FOREIGN KEY(user_id) REFERENCES users(id)
                )
            ''')
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS appointments (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    patient_id INT,
                    date DATE,
                    time TIME,
                    service VARCHAR(100),
                    status VARCHAR(20),
                    notes TEXT,
                    doctor VARCHAR(100) DEFAULT 'Unknown Doctor',
                    specialty VARCHAR(100) DEFAULT 'N/A',
                    FOREIGN KEY(patient_id) REFERENCES patients(id)
                )
            ''')
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS bills (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    patient_id INT,
                    appointment_id INT,
                    amount DECIMAL(10,2),
                    status VARCHAR(20),
                    issued_date DATE,
                    paid_date DATE,
                    FOREIGN KEY(patient_id) REFERENCES patients(id),
                    FOREIGN KEY(appointment_id) REFERENCES appointments(id)
                )
            ''')
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS notifications (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    user_id INT,
                    message TEXT,
                    created_at DATETIME,
                    is_read BOOLEAN DEFAULT FALSE,
                    FOREIGN KEY(user_id) REFERENCES users(id)
                )
            ''')
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS dental_charts (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    patient_id INT,
                    chart_data TEXT,
                    created_at DATETIME,
                    FOREIGN KEY(patient_id) REFERENCES patients(id)
                )
            ''')
            self.conn.commit()

    def close(self):
        if self.conn:
            self.conn.close()

    def create_user(self, name, email, password, role='patient'):
        with self.conn.cursor() as cursor:
            cursor.execute("SELECT id FROM users WHERE username=%s", (email,))
            if cursor.fetchone():
                return False, "Email already registered."
            cursor.execute(
                "INSERT INTO users (username, password, role) VALUES (%s, %s, %s)",
                (email, password, role)
            )
            user_id = cursor.lastrowid
            if role == 'patient':
                cursor.execute(
                    "INSERT INTO patients (name, user_id) VALUES (%s, %s)",
                    (name, user_id)
                )
            self.conn.commit()
            return True, "Registration successful."

    def authenticate_user(self, email, password):
        with self.conn.cursor(pymysql.cursors.DictCursor) as cursor:
            cursor.execute(
                "SELECT * FROM users WHERE username=%s AND password=%s",
                (email, password)
            )
            return cursor.fetchone()

    def create_appointment(self, patient_id, date, time, service, status='pending', notes=None, doctor='Unknown Doctor', specialty='N/A'):
        with self.conn.cursor() as cursor:
            cursor.execute(
                "INSERT INTO appointments (patient_id, date, time, service, status, notes, doctor, specialty) VALUES (%s, %s, %s, %s, %s, %s, %s, %s)",
                (patient_id, date, time, service, status, notes, doctor, specialty)
            )
            self.conn.commit()
            return cursor.lastrowid

    def get_appointments_by_patient(self, patient_id):
        with self.conn.cursor(pymysql.cursors.DictCursor) as cursor:
            cursor.execute(
                "SELECT * FROM appointments WHERE patient_id=%s ORDER BY date DESC, time DESC",
                (patient_id,)
            )
            return cursor.fetchall()

    def create_bill(self, patient_id, appointment_id, amount, status='unpaid', issued_date=None, paid_date=None):
        with self.conn.cursor() as cursor:
            cursor.execute(
                "INSERT INTO bills (patient_id, appointment_id, amount, status, issued_date, paid_date) VALUES (%s, %s, %s, %s, %s, %s)",
                (patient_id, appointment_id, amount, status, issued_date, paid_date)
            )
            self.conn.commit()
            return cursor.lastrowid

    def get_bills_by_patient(self, patient_id):
        with self.conn.cursor(pymysql.cursors.DictCursor) as cursor:
            cursor.execute(
                "SELECT * FROM bills WHERE patient_id=%s ORDER BY issued_date DESC",
                (patient_id,)
            )
            return cursor.fetchall()

    def get_patient_by_user_id(self, user_id):
        with self.conn.cursor(pymysql.cursors.DictCursor) as cursor:
            cursor.execute(
                "SELECT * FROM patients WHERE user_id=%s",
                (user_id,)
            )
            return cursor.fetchone()

    def insert_default_credentials(self):
        """
        Insert default admin and user credentials if they do not exist.
        Admin: admin@gigi.com / admin123
        User: user@gigi.com / user123
        """
        with self.conn.cursor() as cursor:
            # Admin
            cursor.execute("SELECT id FROM users WHERE username=%s", ("admin@gigi.com",))
            if not cursor.fetchone():
                cursor.execute(
                    "INSERT INTO users (username, password, role) VALUES (%s, %s, %s)",
                    ("admin@gigi.com", "admin123", "admin")
                )
            # User
            cursor.execute("SELECT id FROM users WHERE username=%s", ("user@gigi.com",))
            if not cursor.fetchone():
                cursor.execute(
                    "INSERT INTO users (username, password, role) VALUES (%s, %s, %s)",
                    ("user@gigi.com", "user123", "patient")
                )
                user_id = cursor.lastrowid
                cursor.execute(
                    "INSERT INTO patients (name, dob, gender, contact, address, user_id) VALUES (%s, %s, %s, %s, %s, %s)",
                    ("Default User", date(2000,1,1), "Other", "0000000000", "Default Address", user_id)
                )
            self.conn.commit()

    def get_notifications_by_patient(self, user_id):
        with self.conn.cursor(pymysql.cursors.DictCursor) as cursor:
            cursor.execute(
                "SELECT * FROM notifications WHERE user_id=%s ORDER BY created_at DESC",
                (user_id,)
            )
            return cursor.fetchall()

    def mark_notification_as_read(self, notification_id):
        with self.conn.cursor() as cursor:
            cursor.execute(
                "UPDATE notifications SET is_read=1 WHERE id=%s",
                (notification_id,)
            )
            self.conn.commit()

if __name__ == "__main__":
    dm = DataManager()
    print("Database and tables created.")
    dm.close()

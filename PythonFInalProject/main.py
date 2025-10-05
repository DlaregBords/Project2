import sys
import os
from PyQt5.QtWidgets import QApplication
from login import LoginPage  # From root directory

# Ensure patient directory is accessible for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'patient'))

if __name__ == "__main__":
    print("Starting QApplication...")
    app = QApplication(sys.argv)
    print("Creating LoginPage window...")
    try:
        window = LoginPage()
        print("LoginPage window created.")
    except Exception as e:
        print(f"Exception during LoginPage creation: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
    print("Showing LoginPage window...")
    window.show()
    print("Entering app.exec_() loop...")
    sys.exit(app.exec_())

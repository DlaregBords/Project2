from PyQt5.QtWidgets import QApplication, QLabel
import sys

app = QApplication(sys.argv)
window = QLabel("PyQt5 Test Window")
window.show()
app.exec_()

import sys
from PySide6.QtWidgets import QApplication, QMainWindow, QLabel
from PySide6.QtCore import Qt


class MainWindow(QMainWindow):

    def __init__(self):
        super().__init__()

        self.setWindowTitle("AutoTest Studio")
        self.resize(1200, 750)

        label = QLabel("Arduino AutoTest Studio")
        label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        label.setStyleSheet("""
            font-size: 32px;
            font-weight: bold;
            color: #38BDF8;
        """)

        self.setCentralWidget(label)

        self.setStyleSheet("""
            QMainWindow {
                background-color: #0F172A;
            }
        """)


if __name__ == "__main__":
    app = QApplication(sys.argv)

    window = MainWindow()
    window.show()

    sys.exit(app.exec())
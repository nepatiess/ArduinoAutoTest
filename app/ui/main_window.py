
from PySide6.QtWidgets import (
    QMainWindow,
    QWidget,
    QFrame,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QStackedWidget,
    QButtonGroup
)

from PySide6.QtCore import Qt

from app.ui.dashboard import Dashboard
from app.ui.test_manager import TestManager


class MainWindow(QMainWindow):

    def __init__(self):
        super().__init__()

        self.setWindowTitle("AutoTest Studio")
        self.resize(1250, 850)
        self.setMinimumSize(1000, 700)

        self.init_ui()

    def init_ui(self):

        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        main_layout = QHBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        sidebar = self.create_sidebar()
        main_layout.addWidget(sidebar)

        content = QWidget()

        content_layout = QVBoxLayout(content)
        content_layout.setContentsMargins(0, 0, 0, 0)
        content_layout.setSpacing(0)

        header = self.create_header()
        content_layout.addWidget(header)

        self.pages = QStackedWidget()

        # Genel Bakış
        self.dashboard = Dashboard()
        self.pages.addWidget(self.dashboard)

        # Test Yönetimi
        self.test_manager = TestManager()
        self.pages.addWidget(self.test_manager)

        # Henüz geliştirilmeyen sayfalar
        page_names = [
            "Canlı İzleme",
            "Test Geçmişi",
            "Performans Analizi",
            "Seri Port İzleyici",
            "Ayarlar"
        ]

        for name in page_names:

            self.pages.addWidget(
                self.create_placeholder_page(name)
            )

        content_layout.addWidget(self.pages, 1)
        main_layout.addWidget(content, 1)

    def create_sidebar(self):

        sidebar = QFrame()
        sidebar.setObjectName("sidebar")
        sidebar.setFixedWidth(250)

        layout = QVBoxLayout(sidebar)
        layout.setContentsMargins(15, 25, 15, 20)
        layout.setSpacing(8)

        logo = QLabel("AUTOTEST")

        logo.setStyleSheet("""
            color: #38BDF8;
            font-size: 25px;
            font-weight: bold;
        """)

        subtitle = QLabel("Donanım Test Sistemi")

        subtitle.setStyleSheet("""
            color: #64748B;
            font-size: 11px;
        """)

        layout.addWidget(logo)
        layout.addWidget(subtitle)
        layout.addSpacing(30)

        menu_label = QLabel("ÇALIŞMA ALANI")

        menu_label.setStyleSheet("""
            color: #64748B;
            font-size: 11px;
            font-weight: bold;
        """)

        layout.addWidget(menu_label)

        menu_items = [
            "Genel Bakış",
            "Test Yönetimi",
            "Canlı İzleme",
            "Test Geçmişi",
            "Performans Analizi",
            "Seri Port İzleyici",
            "Ayarlar"
        ]

        self.button_group = QButtonGroup(self)
        self.button_group.setExclusive(True)

        for index, name in enumerate(menu_items):

            button = QPushButton(name)
            button.setObjectName("navButton")
            button.setCheckable(True)
            button.setMinimumHeight(45)

            self.button_group.addButton(
                button, index
            )

            button.clicked.connect(
                lambda checked, i=index:
                self.change_page(i)
            )

            layout.addWidget(button)

            if index == 0:
                button.setChecked(True)

        layout.addStretch()

        version = QLabel("Arduino Uno | v1.0")
        version.setStyleSheet("color: #64748B;")

        layout.addWidget(version)

        return sidebar

    def create_header(self):

        header = QFrame()
        header.setObjectName("header")
        header.setFixedHeight(65)

        layout = QHBoxLayout(header)
        layout.setContentsMargins(25, 0, 25, 0)

        self.page_title = QLabel("Genel Bakış")

        self.page_title.setStyleSheet("""
            font-size: 17px;
            font-weight: bold;
        """)

        mode = QLabel("SİMÜLASYON MODU")

        mode.setStyleSheet("""
            color: #FBBF24;
            background-color: #3D321C;
            border-radius: 6px;
            padding: 8px;
            font-size: 11px;
            font-weight: bold;
        """)

        layout.addWidget(self.page_title)
        layout.addStretch()
        layout.addWidget(mode)

        return header

    def create_placeholder_page(self, name):

        page = QWidget()
        layout = QVBoxLayout(page)

        title = QLabel(name)
        title.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        title.setStyleSheet("""
            font-size: 30px;
            font-weight: bold;
            color: #38BDF8;
        """)

        subtitle = QLabel("Geliştirme Aşamasında")

        subtitle.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        subtitle.setStyleSheet(
            "color: #94A3B8;"
        )

        layout.addStretch()
        layout.addWidget(title)
        layout.addWidget(subtitle)
        layout.addStretch()

        return page

    def change_page(self, index):

        self.pages.setCurrentIndex(index)

        button = self.button_group.button(index)

        if button:

            self.page_title.setText(
                button.text()
            )

    def closeEvent(self, event):

        worker = self.test_manager.worker

        if worker and worker.isRunning():

            worker.stop()
            worker.wait()

        event.accept()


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
from app.ui.serial_monitor import SerialMonitor
from app.ui.test_history import TestHistory
from app.ui.performance_analysis import PerformanceAnalysis

from app.database.database_manager import DatabaseManager


class MainWindow(QMainWindow):

    def __init__(self):
        super().__init__()

        self.setWindowTitle("AutoTest Studio")
        self.resize(1250, 850)
        self.setMinimumSize(1000, 700)

        self.database = DatabaseManager()

        self.init_ui()

    def init_ui(self):

        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        main_layout = QHBoxLayout(
            central_widget
        )

        main_layout.setContentsMargins(
            0, 0, 0, 0
        )

        main_layout.setSpacing(0)

        # Sol menü
        sidebar = self.create_sidebar()

        main_layout.addWidget(sidebar)

        # Ana içerik alanı
        content = QWidget()

        content_layout = QVBoxLayout(content)

        content_layout.setContentsMargins(
            0, 0, 0, 0
        )

        content_layout.setSpacing(0)

        header = self.create_header()

        content_layout.addWidget(header)

        self.pages = QStackedWidget()

        # 0 - Genel Bakış
        self.dashboard = Dashboard(
            self.database
        )

        self.pages.addWidget(
            self.dashboard
        )

        # 1 - Test Yönetimi
        self.test_manager = TestManager(
            self.database
        )

        self.pages.addWidget(
            self.test_manager
        )

        # 2 - Canlı İzleme
        self.pages.addWidget(
            self.create_placeholder_page(
                "Canlı İzleme"
            )
        )

        # 3 - Test Geçmişi
        self.test_history = TestHistory(
            self.database
        )

        self.pages.addWidget(
            self.test_history
        )

        # 4 - Performans Analizi
        self.performance_analysis = PerformanceAnalysis(
            self.database
        )

        self.pages.addWidget(
            self.performance_analysis
        )

        # 5 - Seri Port İzleyici
        self.serial_monitor = SerialMonitor()

        self.pages.addWidget(
            self.serial_monitor
        )

        # 6 - Ayarlar
        self.pages.addWidget(
            self.create_placeholder_page(
                "Ayarlar"
            )
        )

        content_layout.addWidget(
            self.pages, 1
        )

        main_layout.addWidget(
            content, 1
        )

    def create_sidebar(self):

        sidebar = QFrame()
        sidebar.setObjectName("sidebar")
        sidebar.setFixedWidth(250)

        layout = QVBoxLayout(sidebar)

        layout.setContentsMargins(
            18, 25, 18, 20
        )

        layout.setSpacing(8)

        title = QLabel("AUTOTEST")

        title.setStyleSheet(
            "font-size: 28px;"
            "font-weight: bold;"
            "color: #38BDF8;"
        )

        subtitle = QLabel(
            "Donanım Test Sistemi"
        )

        subtitle.setStyleSheet(
            "color: #94A3B8;"
            "font-size: 13px;"
        )

        layout.addWidget(title)
        layout.addWidget(subtitle)

        layout.addSpacing(25)

        section_label = QLabel(
            "ÇALIŞMA ALANI"
        )

        section_label.setStyleSheet(
            "color: #64748B;"
            "font-size: 11px;"
            "font-weight: bold;"
        )

        layout.addWidget(section_label)

        self.button_group = QButtonGroup(self)
        self.button_group.setExclusive(True)

        menu_items = [
            "Genel Bakış",
            "Test Yönetimi",
            "Canlı İzleme",
            "Test Geçmişi",
            "Performans Analizi",
            "Seri Port İzleyici",
            "Ayarlar"
        ]

        for index, name in enumerate(menu_items):

            button = QPushButton(name)

            button.setObjectName(
                "navButton"
            )

            button.setCheckable(True)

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

        footer = QLabel(
            "Arduino Uno | v1.0"
        )

        footer.setStyleSheet(
            "color: #64748B;"
            "font-size: 12px;"
        )

        layout.addWidget(footer)

        return sidebar

    def create_header(self):

        header = QFrame()
        header.setObjectName("header")
        header.setFixedHeight(65)

        layout = QHBoxLayout(header)

        layout.setContentsMargins(
            30, 0, 30, 0
        )

        self.page_title = QLabel(
            "Genel Bakış"
        )

        self.page_title.setStyleSheet(
            "font-size: 20px;"
            "font-weight: bold;"
        )

        self.mode_label = QLabel(
            "SİMÜLASYON MODU"
        )

        self.mode_label.setStyleSheet(
            "color: #FBBF24;"
            "font-size: 12px;"
            "font-weight: bold;"
        )

        layout.addWidget(self.page_title)
        layout.addStretch()
        layout.addWidget(self.mode_label)

        return header

    def create_placeholder_page(self, name):

        page = QWidget()

        layout = QVBoxLayout(page)

        layout.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        title = QLabel(name)

        title.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        title.setStyleSheet(
            "font-size: 30px;"
            "font-weight: bold;"
        )

        subtitle = QLabel(
            "Geliştirme Aşamasında"
        )

        subtitle.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        subtitle.setStyleSheet(
            "color: #94A3B8;"
        )

        layout.addWidget(title)
        layout.addWidget(subtitle)

        return page

    def change_page(self, index):

        self.pages.setCurrentIndex(index)

        button = self.button_group.button(index)

        if button:

            self.page_title.setText(
                button.text()
            )

        if index == 3:

            self.test_history.refresh_history()

        elif index == 4:

            self.performance_analysis.refresh_analysis()

    def closeEvent(self, event):

        worker = self.test_manager.worker

        if worker and worker.isRunning():

            worker.stop()
            worker.wait()

        try:

            self.serial_monitor.shutdown()

        except Exception as error:

            print(
                f"Seri port kapatma hatası: {error}"
            )

        event.accept()

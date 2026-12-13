from PySide6.QtWidgets import (QMainWindow, QWidget, QFrame, QVBoxLayout,
    QHBoxLayout, QLabel, QPushButton, QStackedWidget, QButtonGroup, QFileDialog, QMessageBox)
from PySide6.QtCore import Qt
from app.ui.dashboard import Dashboard
from app.ui.test_manager import TestManager
from app.ui.serial_monitor import SerialMonitor
from app.ui.test_history import TestHistory
from app.ui.performance_analysis import PerformanceAnalysis
from app.ui.settings import SettingsPage
from app.ui.live_monitor import LiveMonitor
from app.analysis.report_exporter import export_csv, export_pdf
from app.database.database_manager import DatabaseManager
from app.communication.connection_manager import ConnectionManager


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("AutoTest Studio")
        self.resize(1250, 850)
        self.setMinimumSize(1000, 700)
        self.database = DatabaseManager()
        self.connection_manager = ConnectionManager()
        self.init_ui()
        self.sync_state()

    def init_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        main = QHBoxLayout(central)
        main.setContentsMargins(0, 0, 0, 0)
        main.setSpacing(0)
        main.addWidget(self.create_sidebar())
        content = QWidget()
        layout = QVBoxLayout(content)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        layout.addWidget(self.create_header())
        self.pages = QStackedWidget()
        self.live_monitor = LiveMonitor()
        self._observed_workers = {}
        self.dashboard = Dashboard(self.database, self.connection_manager)
        self.test_manager = TestManager(self.database, self.connection_manager)
        self.test_history = TestHistory(self.database)
        self.performance_analysis = PerformanceAnalysis(self.database)
        self.serial_monitor = SerialMonitor(self.connection_manager)
        self.settings_page = SettingsPage(self.connection_manager)
        for page in (self.dashboard, self.test_manager,
                     self.live_monitor,
                     self.test_history, self.performance_analysis,
                     self.serial_monitor, self.settings_page):
            self.pages.addWidget(page)
        layout.addWidget(self.pages, 1)
        main.addWidget(content, 1)
        self.dashboard.busy_changed.connect(self.sync_state)
        self.test_manager.busy_changed.connect(self.sync_state)
        self.settings_page.busy_changed.connect(self.sync_state)
        self.settings_page.mode_changed.connect(self.sync_state)
        self.settings_page.connection_changed.connect(self.sync_state)

    def create_sidebar(self):
        sidebar = QFrame()
        sidebar.setObjectName("sidebar")
        sidebar.setFixedWidth(250)
        layout = QVBoxLayout(sidebar)
        layout.setContentsMargins(18, 25, 18, 20)
        layout.setSpacing(8)
        title = QLabel("AUTOTEST")
        title.setStyleSheet("font-size: 28px; font-weight: bold; color: #38BDF8;")
        layout.addWidget(title)
        subtitle = QLabel("Donanım Test Sistemi")
        subtitle.setStyleSheet("color: #94A3B8; font-size: 13px;")
        layout.addWidget(subtitle)
        layout.addSpacing(25)
        section = QLabel("ÇALIŞMA ALANI")
        section.setStyleSheet("color: #64748B; font-size: 11px; font-weight: bold;")
        layout.addWidget(section)
        self.button_group = QButtonGroup(self)
        self.button_group.setExclusive(True)
        for index, name in enumerate(("Genel Bakış", "Test Yönetimi", "Canlı İzleme",
                "Test Geçmişi", "Performans Analizi", "Seri Port İzleyici", "Ayarlar")):
            button = QPushButton(name)
            button.setObjectName("navButton")
            button.setCheckable(True)
            self.button_group.addButton(button, index)
            button.clicked.connect(lambda checked, i=index: self.change_page(i))
            layout.addWidget(button)
            if index == 0:
                button.setChecked(True)
        layout.addStretch()
        footer = QLabel("Arduino Uno | v1.0")
        footer.setStyleSheet("color: #64748B; font-size: 12px;")
        layout.addWidget(footer)
        return sidebar

    def create_header(self):
        header = QFrame()
        header.setObjectName("header")
        header.setFixedHeight(58)
        layout = QHBoxLayout(header)
        layout.setContentsMargins(30, 0, 30, 0)
        self.page_title = QLabel("Genel Bakış")
        self.page_title.setStyleSheet("font-size: 20px; font-weight: bold;")
        self.mode_label = QLabel()
        layout.addWidget(self.page_title)
        layout.addStretch()
        layout.addWidget(self.mode_label)
        self.export_buttons = []
        for kind in ("CSV", "PDF"):
            button = QPushButton(kind)
            button.clicked.connect(lambda checked=False, k=kind: self.export_results(k))
            layout.addWidget(button)
            self.export_buttons.append(button)
        return header

    def create_placeholder_page(self, name):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title = QLabel(name)
        title.setStyleSheet("font-size: 30px; font-weight: bold;")
        layout.addWidget(title)
        layout.addWidget(QLabel("Geliştirme Aşamasında"))
        return page

    def sync_state(self, *args):
        for page in (self.dashboard, self.test_manager):
            worker = page.worker
            if not page.busy:
                self._observed_workers.pop(page, None)
            if page.busy and worker is not None and self._observed_workers.get(page) is not worker:
                worker.result_ready.connect(self.live_monitor.add_result)
                self._observed_workers[page] = worker
        dashboard_busy = self.dashboard.busy
        test_busy = self.test_manager.busy
        connection_busy = self.settings_page.busy
        self.dashboard.set_external_busy(test_busy or connection_busy)
        self.test_manager.set_external_busy(dashboard_busy or connection_busy)
        self.settings_page.set_external_busy(dashboard_busy or test_busy)
        if connection_busy:
            label, color = "BAĞLANTI İŞLEMİ...", "#38BDF8"
        else:
            status = self.connection_manager.get_status()
            if status['mode'] == 'hardware':
                if status['connected']:
                    label, color = f"GERÇEK DONANIM MODU | {status['port']}", "#4ADE80"
                else:
                    label, color = "DONANIM BAĞLANTISI YOK", "#F87171"
            else:
                label, color = "SİMÜLASYON MODU", "#FBBF24"
            self.dashboard.refresh_connection_status()
            self.test_manager.refresh_connection_status()
            self.serial_monitor.refresh_status()
            if not (dashboard_busy or test_busy):
                self.settings_page.refresh_status()
        self.mode_label.setText(label)
        self.mode_label.setStyleSheet(f"color: {color}; font-size: 12px; font-weight: bold;")

    def change_page(self, index):
        self.pages.setCurrentIndex(index)
        for button in self.export_buttons:
            button.setVisible(index in (0, 1))
        self.page_title.setText(self.button_group.button(index).text())
        if index == 3:
            self.test_history.refresh_history()
        elif index == 4:
            self.performance_analysis.refresh_analysis()
        elif index == 6 and not (self.settings_page.busy or self.settings_page.external_busy):
            self.settings_page.refresh_ports()
            self.settings_page.refresh_status()

    def export_results(self, kind):
        page = self.dashboard if self.pages.currentIndex() == 0 else self.test_manager if self.pages.currentIndex() == 1 else None
        if page is None or page.busy or not page.results:
            QMessageBox.information(self, "Raporlama", "Genel Bakış veya Test Yönetimi sayfasında tamamlanmış sonuçları açın.")
            return
        path, _ = QFileDialog.getSaveFileName(self, "Raporu Kaydet", f"autotest.{kind.lower()}", f"{kind} (*.{kind.lower()})")
        if not path:
            return
        if not path.lower().endswith('.' + kind.lower()):
            path += '.' + kind.lower()
        try:
            (export_csv if kind == "CSV" else export_pdf)(path, list(page.results), page.session_id)
        except Exception as error:
            QMessageBox.critical(self, "Raporlama Hatası", str(error))
        else:
            QMessageBox.information(self, "Raporlama", "Rapor kaydedildi.")

    def closeEvent(self, event):
        for component in (self.dashboard, self.test_manager, self.settings_page,
                          self.serial_monitor, self.connection_manager):
            try:
                component.shutdown()
            except Exception as error:
                print(f"Kapatma hatası: {error}")
        event.accept()

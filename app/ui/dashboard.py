
from uuid import uuid4

from PySide6.QtCore import Signal
from PySide6.QtGui import QColor

from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QComboBox,
    QSpinBox,
    QHBoxLayout,
    QLabel,
    QFrame,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QHeaderView,
    QAbstractItemView,
    QProgressBar,
    QMessageBox
)

from app.communication.connection_manager import ConnectionManager

from app.core.test_engine import TestEngine
from app.core.test_worker import TestWorker


class Dashboard(QWidget):

    busy_changed = Signal(bool)

    def __init__(
        self,
        database,
        connection_manager=None
    ):

        super().__init__()

        self.database = database

        self.connection_manager = (
            connection_manager
            if connection_manager is not None
            else ConnectionManager()
        )

        self.worker = None
        self.results = []
        self.session_id = None

        self.busy = False
        self.external_busy = False
        self.database_error = False

        self.last_mode = (
            self.connection_manager.mode
        )

        self.init_ui()

        self.refresh_connection_status()

    def init_ui(self):

        layout = QVBoxLayout(self)

        layout.setContentsMargins(
            24, 14, 24, 14
        )

        layout.setSpacing(10)

        # Sayfa başlığı
        title = QLabel("Genel Bakış")

        title.setStyleSheet(
            "font-size: 30px;"
            "font-weight: bold;"
        )

        subtitle = QLabel(
            "Donanım Test ve Tanılama Paneli"
        )

        subtitle.setStyleSheet(
            "color: #94A3B8;"
        )

        layout.addWidget(subtitle)

        # Bağlantı bilgileri
        connection_card = QFrame()

        connection_card.setObjectName(
            "card"
        )

        connection_layout = QHBoxLayout(
            connection_card
        )

        connection_layout.setContentsMargins(
            16, 9, 16, 9
        )

        device_layout = QVBoxLayout()

        self.device_label = QLabel(
            "Arduino UNO"
        )

        self.device_label.setStyleSheet(
            "font-size: 18px;"
            "font-weight: bold;"
            "color: #38BDF8;"
        )

        self.source_label = QLabel(
            "Çalışma modu: Simülasyon"
        )

        self.source_label.setStyleSheet(
            "color: #94A3B8;"
        )

        device_layout.addWidget(
            self.device_label
        )

        device_layout.addWidget(
            self.source_label
        )

        connection_layout.addLayout(
            device_layout
        )

        connection_layout.addStretch()

        self.connection_label = QLabel(
            "Fiziksel bağlantı yok"
        )

        connection_label_style = (
            "color: #FBBF24;"
            "font-weight: bold;"
        )

        self.connection_label.setStyleSheet(
            connection_label_style
        )

        connection_layout.addWidget(
            self.connection_label
        )

        layout.addWidget(connection_card)

        # İstatistik kartları
        cards_layout = QHBoxLayout()

        cards_layout.setSpacing(12)

        total_card, self.total_label = (
            self.create_card(
                "Toplam Test",
                "0",
                "#38BDF8"
            )
        )

        passed_card, self.passed_label = (
            self.create_card(
                "Başarılı",
                "0",
                "#4ADE80"
            )
        )

        failed_card, self.failed_label = (
            self.create_card(
                "Başarısız",
                "0",
                "#F87171"
            )
        )

        rate_card, self.rate_label = (
            self.create_card(
                "Başarı Oranı",
                "%0",
                "#4ADE80"
            )
        )

        cards_layout.addWidget(total_card)
        cards_layout.addWidget(passed_card)
        cards_layout.addWidget(failed_card)
        cards_layout.addWidget(rate_card)

        layout.addLayout(cards_layout)

        # Ortalama test süresi
        duration_card = QFrame()

        duration_card.setObjectName(
            "card"
        )

        duration_layout = QHBoxLayout(
            duration_card
        )

        duration_layout.setContentsMargins(
            16, 7, 16, 7
        )

        duration_title = QLabel(
            "Ortalama Test Süresi"
        )

        duration_title.setStyleSheet(
            "color: #94A3B8;"
        )

        self.duration_label = QLabel(
            "0.000 ms"
        )

        self.duration_label.setStyleSheet(
            "color: #38BDF8;"
            "font-size: 22px;"
            "font-weight: bold;"
        )

        duration_layout.addWidget(
            duration_title
        )

        duration_layout.addStretch()

        duration_layout.addWidget(
            self.duration_label
        )

        layout.addWidget(duration_card)

        # Test sonuçları
        table_title = QLabel(
            "Donanım Test Durumu"
        )

        table_title.setStyleSheet(
            "font-size: 18px;"
            "font-weight: bold;"
        )

        layout.addWidget(table_title)

        self.table = QTableWidget(5, 5)

        self.table.setHorizontalHeaderLabels([
            "Test Adı",
            "Beklenen",
            "Ölçülen",
            "Süre (ms)",
            "Durum"
        ])

        self.table.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.Stretch
        )

        self.table.verticalHeader().setVisible(
            False
        )

        self.table.setAlternatingRowColors(
            True
        )

        self.table.setEditTriggers(
            QAbstractItemView.EditTrigger.NoEditTriggers
        )

        layout.addWidget(self.table, 1)

        # İlerleme bilgisi
        self.progress = QProgressBar()

        self.progress.setRange(0, 100)

        self.progress.setValue(0)

        layout.addWidget(self.progress)

        self.status_label = QLabel(
            "Test başlatılması bekleniyor."
        )

        self.status_label.setStyleSheet(
            "color: #94A3B8;"
        )

        layout.addWidget(self.status_label)

        speed_layout = QHBoxLayout()
        speed_layout.addWidget(QLabel("Test hızı:"))
        self.speed_combo = QComboBox()
        self.speed_combo.addItem("Performans Modu", False)
        self.speed_combo.addItem("Sunum Modu", True)
        speed_layout.addWidget(self.speed_combo)
        speed_layout.addWidget(QLabel("Bekleme:"))
        self.delay_spin = QSpinBox()
        self.delay_spin.setRange(1, 5)
        self.delay_spin.setValue(2)
        self.delay_spin.setSuffix(" sn")
        self.delay_spin.setEnabled(False)
        speed_layout.addWidget(self.delay_spin)
        speed_layout.addStretch()
        self.speed_combo.currentIndexChanged.connect(self.update_controls)
        layout.addLayout(speed_layout)

        # Test kontrol butonları
        button_layout = QHBoxLayout()

        self.run_button = QPushButton(
            "Tüm Testleri Başlat"
        )

        self.stop_button = QPushButton(
            "Testleri Durdur"
        )

        self.run_button.setMinimumHeight(36)

        self.stop_button.setMinimumHeight(36)

        self.stop_button.setEnabled(False)

        self.run_button.clicked.connect(
            self.run_tests
        )

        self.stop_button.clicked.connect(
            self.stop_tests
        )

        button_layout.addWidget(
            self.run_button, 2
        )

        button_layout.addWidget(
            self.stop_button, 1
        )

        layout.addLayout(button_layout)

        self.reset_results()

    def create_card(
        self,
        title,
        value,
        color
    ):

        card = QFrame()

        card.setObjectName("card")

        card.setMinimumHeight(76)

        layout = QVBoxLayout(card)

        layout.setContentsMargins(
            12, 8, 12, 8
        )

        title_label = QLabel(title)

        title_label.setStyleSheet(
            "color: #94A3B8;"
            "font-size: 13px;"
        )

        value_label = QLabel(value)

        value_label.setStyleSheet(
            f"color: {color};"
            "font-size: 30px;"
            "font-weight: bold;"
        )

        layout.addWidget(title_label)

        layout.addWidget(value_label)

        return card, value_label

    def reset_results(self):

        self.results = []

        self.table.clearContents()

        self.table.setRowCount(
            len(TestEngine.TEST_NAMES)
        )

        self.test_rows = {}

        for row, (test_id, name) in enumerate(
            TestEngine.TEST_NAMES.items()
        ):

            self.test_rows[test_id] = row

            self.table.setItem(
                row, 0,
                QTableWidgetItem(name)
            )

            for column in range(1, 4):

                self.table.setItem(
                    row,
                    column,
                    QTableWidgetItem("-")
                )

            status_item = QTableWidgetItem(
                "Bekliyor"
            )

            status_item.setForeground(
                QColor("#94A3B8")
            )

            self.table.setItem(
                row, 4, status_item
            )

            self.table.setRowHeight(row, 30)

        self.progress.setValue(0)

        self.update_statistics()

        self.status_label.setText(
            "Test başlatılması bekleniyor."
        )

    def refresh_connection_status(self):

        status = (
            self.connection_manager.get_status()
        )

        mode = status["mode"]

        connected = status["connected"]

        if mode != self.last_mode:

            if not self.busy:

                self.reset_results()

                self.last_mode = mode

        if mode == "hardware":

            self.source_label.setText(
                "Çalışma modu: Gerçek Donanım"
            )

            if connected:

                self.connection_label.setText(
                    f"Bağlı | {status['port']}"
                )

                color = "#4ADE80"

            else:

                self.connection_label.setText(
                    "Bağlantı doğrulanamadı"
                )

                color = "#F87171"

        else:

            self.source_label.setText(
                "Çalışma modu: Simülasyon"
            )

            self.connection_label.setText(
                "Fiziksel bağlantı yok"
            )

            color = "#FBBF24"

        self.connection_label.setStyleSheet(
            f"color: {color};"
            "font-weight: bold;"
        )

        self.update_controls()

    def run_tests(self):

        if self.busy or self.external_busy:
            return

        if self.worker and self.worker.isRunning():
            return

        try:

            device = (
                self.connection_manager.get_device()
            )

            engine = TestEngine(device)

        except Exception as error:

            QMessageBox.warning(
                self,
                "Bağlantı Hatası",
                str(error)
            )

            return

        self.reset_results()

        self.database_error = False

        self.session_id = str(uuid4())

        self.status_label.setText(
            "Donanım testleri çalıştırılıyor..."
        )

        self.worker = TestWorker(
            engine,
            list(TestEngine.TEST_NAMES.keys()),
            1,
            display_delay=self.delay_spin.value() if self.speed_combo.currentData() else 0.0
        )

        self.worker.result_ready.connect(
            self.add_result
        )

        self.worker.tests_completed.connect(
            self.finish_tests
        )

        self.worker.error_occurred.connect(
            self.handle_error
        )

        self.worker.finished.connect(
            self.worker_finished
        )

        self.set_running_state(True)

        self.worker.start()

    def add_result(
        self,
        result,
        completed,
        total,
        repeat_number
    ):

        if self.database_error:
            return

        # Test sonucunu veri tabanına kaydet
        try:

            self.database.save_result(
                result,
                self.session_id
            )

        except Exception as error:

            self.database_error = True

            self.stop_tests()

            self.status_label.setText(
                "Test sonucu kaydedilemedi."
            )

            QMessageBox.critical(
                self,
                "Veri Tabanı Hatası",
                str(error)
            )

            return

        self.results.append(result)

        row = self.test_rows.get(
            result.test_id
        )

        if row is not None:

            self.table.setItem(
                row, 1,
                QTableWidgetItem(
                    result.expected
                )
            )

            self.table.setItem(
                row, 2,
                QTableWidgetItem(
                    result.measured
                )
            )

            self.table.setItem(
                row, 3,
                QTableWidgetItem(
                    f"{result.duration_ms:.3f}"
                )
            )

            status_item = QTableWidgetItem(
                "BAŞARILI"
                if result.passed
                else "BAŞARISIZ"
            )

            status_item.setForeground(
                QColor(
                    "#4ADE80"
                    if result.passed
                    else "#F87171"
                )
            )

            status_item.setToolTip(
                result.message
            )

            self.table.setItem(
                row, 4, status_item
            )

        progress_value = (
            int(completed / total * 100)
            if total > 0
            else 0
        )

        self.progress.setValue(
            progress_value
        )

        self.status_label.setText(
            f"Tamamlanan test: "
            f"{completed}/{total}"
        )

        self.update_statistics()

    def update_statistics(self):

        stats = TestEngine.calculate_statistics(
            self.results
        )

        self.total_label.setText(
            str(stats["total"])
        )

        self.passed_label.setText(
            str(stats["passed"])
        )

        self.failed_label.setText(
            str(stats["failed"])
        )

        self.rate_label.setText(
            f"%{stats['success_rate']:.1f}"
        )

        self.duration_label.setText(
            f"{stats['average_duration']:.3f} ms"
        )

    def finish_tests(self, results):

        if self.database_error:

            self.status_label.setText(
                "Veri tabanı hatası nedeniyle "
                "test durduruldu."
            )

            return

        self.update_statistics()

        if self.worker.isInterruptionRequested():

            self.status_label.setText(
                "Test işlemi durduruldu."
            )

        else:

            self.progress.setValue(100)

            self.status_label.setText(
                f"Testler tamamlandı. "
                f"Toplam {len(self.results)} "
                f"test gerçekleştirildi."
            )

    def stop_tests(self):

        if self.worker and self.worker.isRunning():

            self.worker.stop()

            self.stop_button.setEnabled(False)

            self.status_label.setText(
                "Testler durduruluyor..."
            )

    def handle_error(self, message):

        self.status_label.setText(
            "Test sırasında hata oluştu."
        )

        QMessageBox.critical(
            self,
            "Test Hatası",
            str(message)
        )

    def worker_finished(self):

        self.set_running_state(False)

        self.refresh_connection_status()

        if self.worker is not None:

            self.worker.deleteLater()

            self.worker = None

    def set_running_state(self, running):

        self.busy = running

        self.update_controls()

        self.busy_changed.emit(running)

    def set_external_busy(self, busy):

        self.external_busy = busy

        self.update_controls()

    def update_controls(self):

        hardware_mode = (
            self.connection_manager.is_hardware_mode
        )

        device_ready = (
            not hardware_mode
            or self.connection_manager.is_connected
        )

        locked = self.busy or self.external_busy
        self.speed_combo.setEnabled(not locked)
        self.delay_spin.setEnabled(not locked and bool(self.speed_combo.currentData()))

        self.run_button.setEnabled(
            not self.busy
            and not self.external_busy
            and device_ready
        )

        self.stop_button.setEnabled(
            self.busy
        )

    def shutdown(self):

        if self.worker and self.worker.isRunning():

            self.worker.stop()

            self.worker.wait()

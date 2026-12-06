
from uuid import uuid4

from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QFrame,
    QCheckBox,
    QSpinBox,
    QPushButton,
    QProgressBar,
    QTableWidget,
    QTableWidgetItem,
    QHeaderView,
    QAbstractItemView,
    QMessageBox
)

from PySide6.QtGui import QColor

from app.communication.simulator import ArduinoSimulator
from app.core.test_engine import TestEngine
from app.core.test_worker import TestWorker


class TestManager(QWidget):

    def __init__(self, database):
        super().__init__()

        self.database = database
        self.session_id = None
        self.database_error = False

        self.engine = TestEngine(ArduinoSimulator())
        self.worker = None
        self.results = []
        self.checkboxes = {}

        self.init_ui()

    def init_ui(self):

        layout = QVBoxLayout(self)
        layout.setContentsMargins(30, 25, 30, 25)
        layout.setSpacing(15)

        # Sayfa başlığı
        title = QLabel("Test Yönetimi")
        title.setStyleSheet(
            "font-size: 30px; font-weight: bold;"
        )

        subtitle = QLabel(
            "Donanım testlerini yapılandırın ve çalıştırın."
        )
        subtitle.setStyleSheet("color: #94A3B8;")

        layout.addWidget(title)
        layout.addWidget(subtitle)

        # Test seçim alanı
        config_card = QFrame()
        config_card.setObjectName("card")

        config_layout = QVBoxLayout(config_card)
        config_layout.setContentsMargins(20, 15, 20, 15)
        config_layout.setSpacing(10)

        config_title = QLabel("Test Seçimi")
        config_title.setStyleSheet(
            "font-size: 18px; font-weight: bold;"
        )

        config_layout.addWidget(config_title)

        for test_id, name in TestEngine.TEST_NAMES.items():

            checkbox = QCheckBox(name)
            checkbox.setChecked(True)

            checkbox.toggled.connect(
                self.update_planned_count
            )

            self.checkboxes[test_id] = checkbox
            config_layout.addWidget(checkbox)

        # Tekrar sayısı
        repeat_layout = QHBoxLayout()

        repeat_layout.addWidget(
            QLabel("Test tekrar sayısı:")
        )

        self.repeat_spin = QSpinBox()
        self.repeat_spin.setRange(1, 100)
        self.repeat_spin.setValue(1)

        self.repeat_spin.valueChanged.connect(
            self.update_planned_count
        )

        repeat_layout.addWidget(self.repeat_spin)
        repeat_layout.addStretch()

        config_layout.addLayout(repeat_layout)

        self.planned_label = QLabel(
            "Planlanan test sayısı: 5"
        )

        config_layout.addWidget(self.planned_label)

        layout.addWidget(config_card)

        # Başlatma ve durdurma butonları
        button_layout = QHBoxLayout()

        self.start_button = QPushButton(
            "Seçili Testleri Başlat"
        )

        self.stop_button = QPushButton(
            "Testleri Durdur"
        )

        self.stop_button.setEnabled(False)

        self.start_button.clicked.connect(
            self.start_tests
        )

        self.stop_button.clicked.connect(
            self.stop_tests
        )

        button_layout.addWidget(self.start_button)
        button_layout.addWidget(self.stop_button)

        layout.addLayout(button_layout)

        # İlerleme çubuğu
        self.progress = QProgressBar()
        self.progress.setRange(0, 100)
        self.progress.setValue(0)

        layout.addWidget(self.progress)

        self.status_label = QLabel(
            "Test başlatılması bekleniyor."
        )

        layout.addWidget(self.status_label)

        # İstatistik alanı
        self.stats_label = QLabel(
            "Başarılı: 0 | Başarısız: 0 | Başarı oranı: %0"
        )

        self.stats_label.setStyleSheet(
            "color: #38BDF8; font-weight: bold;"
        )

        layout.addWidget(self.stats_label)

        # Test sonuçları tablosu
        self.table = QTableWidget(0, 6)

        self.table.setHorizontalHeaderLabels([
            "Tekrar",
            "Test Adı",
            "Beklenen",
            "Ölçülen",
            "Süre (ms)",
            "Durum"
        ])

        self.table.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.Stretch
        )

        self.table.verticalHeader().setVisible(False)

        self.table.setAlternatingRowColors(True)

        self.table.setEditTriggers(
            QAbstractItemView.EditTrigger.NoEditTriggers
        )

        layout.addWidget(self.table, 1)

        self.update_planned_count()

    def get_selected_tests(self):

        return [
            test_id
            for test_id, checkbox in self.checkboxes.items()
            if checkbox.isChecked()
        ]

    def update_planned_count(self):

        selected_count = len(
            self.get_selected_tests()
        )

        total = (
            selected_count * self.repeat_spin.value()
        )

        self.planned_label.setText(
            f"Planlanan test sayısı: {total}"
        )

    def start_tests(self):

        if self.worker and self.worker.isRunning():
            return

        selected_tests = self.get_selected_tests()

        if not selected_tests:

            QMessageBox.warning(
                self,
                "Test Seçilmedi",
                "En az bir test seçmelisiniz."
            )

            return

        repeat_count = self.repeat_spin.value()

        # Yeni test oturumu oluştur
        self.session_id = str(uuid4())
        self.database_error = False

        self.results = []
        self.table.setRowCount(0)
        self.progress.setValue(0)

        self.stats_label.setText(
            "Başarılı: 0 | Başarısız: 0 | Başarı oranı: %0"
        )

        self.status_label.setText(
            "Testler çalıştırılıyor..."
        )

        self.set_running_state(True)

        self.worker = TestWorker(
            self.engine,
            selected_tests,
            repeat_count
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
                f"Test sonucu kaydedilemedi: {error}"
            )

            return

        # Kaydedilen sonucu listeye ekle
        self.results.append(result)

        # Tabloya yeni satır ekle
        row = self.table.rowCount()
        self.table.insertRow(row)

        values = [
            str(repeat_number),
            result.name,
            result.expected,
            result.measured,
            f"{result.duration_ms:.3f}"
        ]

        for column, value in enumerate(values):

            self.table.setItem(
                row,
                column,
                QTableWidgetItem(str(value))
            )

        # Test durumunu belirle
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

        status_item.setToolTip(result.message)

        self.table.setItem(row, 5, status_item)
        self.table.scrollToBottom()

        # İlerleme çubuğunu güncelle
        progress_value = (
            int(completed / total * 100)
            if total > 0 else 0
        )

        self.progress.setValue(progress_value)

        self.status_label.setText(
            f"Tamamlanan test: {completed}/{total}"
        )

        self.update_statistics()

    def update_statistics(self):

        stats = self.engine.calculate_statistics(
            self.results
        )

        self.stats_label.setText(
            f"Başarılı: {stats['passed']} | "
            f"Başarısız: {stats['failed']} | "
            f"Başarı oranı: %{stats['success_rate']:.1f}"
        )

    def finish_tests(self, results):

        if self.database_error:

            self.status_label.setText(
                "Veri tabanı hatası nedeniyle test durduruldu."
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
                f"Toplam {len(self.results)} test gerçekleştirildi."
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

    def set_running_state(self, running):

        self.start_button.setEnabled(not running)
        self.stop_button.setEnabled(running)
        self.repeat_spin.setEnabled(not running)

        for checkbox in self.checkboxes.values():
            checkbox.setEnabled(not running)

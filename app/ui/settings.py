
from PySide6.QtCore import QThread, Signal

from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QGridLayout,
    QLabel,
    QFrame,
    QPushButton,
    QComboBox,
    QRadioButton,
    QButtonGroup,
    QMessageBox,
    QScrollArea
)


class ConnectionWorker(QThread):

    success = Signal(object)
    error = Signal(str)

    def __init__(self, operation, parent=None):
        super().__init__(parent)

        self.operation = operation

    def run(self):

        try:

            result = self.operation()

            self.success.emit(result)

        except Exception as error:

            self.error.emit(str(error))


class SettingsPage(QWidget):

    mode_changed = Signal(str)
    connection_changed = Signal(bool)
    busy_changed = Signal(bool)

    def __init__(self, connection_manager):
        super().__init__()

        self.connection_manager = connection_manager

        self.worker = None
        self.busy = False
        self.external_busy = False

        self.init_ui()

        self.refresh_ports()
        self.refresh_status()

    def init_ui(self):

        root_layout = QVBoxLayout(self)

        root_layout.setContentsMargins(
            0, 0, 0, 0
        )

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)

        content = QWidget()

        layout = QVBoxLayout(content)

        layout.setContentsMargins(
            24, 14, 24, 14
        )

        layout.setSpacing(10)

        # Sayfa başlığı
        title = QLabel("Ayarlar")

        title.setStyleSheet(
            "font-size: 30px;"
            "font-weight: bold;"
        )

        subtitle = QLabel(
            "Donanım bağlantısı ve uygulama "
            "yapılandırması"
        )

        subtitle.setStyleSheet(
            "color: #94A3B8;"
        )

        layout.addWidget(subtitle)

        layout.addWidget(
            self.create_mode_card()
        )

        layout.addWidget(
            self.create_connection_card()
        )

        layout.addWidget(
            self.create_device_card()
        )

        layout.addWidget(
            self.create_application_card()
        )

        layout.addStretch()

        scroll.setWidget(content)

        root_layout.addWidget(scroll)

    def create_card(self, title):

        card = QFrame()

        card.setObjectName("card")

        layout = QVBoxLayout(card)

        layout.setContentsMargins(
            16, 10, 16, 10
        )

        layout.setSpacing(8)

        title_label = QLabel(title)

        title_label.setStyleSheet(
            "font-size: 18px;"
            "font-weight: bold;"
        )

        layout.addWidget(title_label)

        return card, layout

    def create_mode_card(self):

        card, layout = self.create_card(
            "Çalışma Modu"
        )

        self.simulation_radio = QRadioButton(
            "Simülasyon Modu"
        )

        self.hardware_radio = QRadioButton(
            "Gerçek Donanım Modu"
        )

        self.mode_group = QButtonGroup(self)

        self.mode_group.addButton(
            self.simulation_radio
        )

        self.mode_group.addButton(
            self.hardware_radio
        )

        self.simulation_radio.setChecked(True)

        simulation_description = QLabel(
            "Fiziksel donanım olmadan "
            "test çalıştır."
        )

        simulation_description.setStyleSheet(
            "color: #94A3B8;"
            "padding-left: 24px;"
        )

        hardware_description = QLabel(
            "Arduino UNO üzerinden "
            "gerçek donanım testleri çalıştır."
        )

        hardware_description.setStyleSheet(
            "color: #94A3B8;"
            "padding-left: 24px;"
        )

        layout.addWidget(self.simulation_radio)
        layout.addWidget(simulation_description)

        layout.addSpacing(5)

        layout.addWidget(self.hardware_radio)
        layout.addWidget(hardware_description)

        self.simulation_radio.clicked.connect(
            self.select_simulation
        )

        self.hardware_radio.clicked.connect(
            self.update_controls
        )

        self.mode_status = QLabel(
            "Aktif mod: Simülasyon"
        )

        self.mode_status.setStyleSheet(
            "color: #FBBF24;"
            "font-weight: bold;"
        )

        layout.addWidget(self.mode_status)

        return card

    def create_connection_card(self):

        card, layout = self.create_card(
            "Seri Port Ayarları"
        )

        grid = QGridLayout()

        grid.setSpacing(10)

        grid.addWidget(
            QLabel("Seri Port:"),
            0, 0
        )

        self.port_combo = QComboBox()

        self.port_combo.setMinimumHeight(35)

        grid.addWidget(
            self.port_combo,
            0, 1
        )

        grid.addWidget(
            QLabel("Baud Rate:"),
            1, 0
        )

        self.baud_combo = QComboBox()

        self.baud_combo.addItem("115200")

        self.baud_combo.setMinimumHeight(35)

        grid.addWidget(
            self.baud_combo,
            1, 1
        )

        grid.setColumnStretch(1, 1)

        layout.addLayout(grid)

        button_layout = QHBoxLayout()

        self.refresh_button = QPushButton(
            "Portları Yenile"
        )

        self.connect_button = QPushButton(
            "Bağlan"
        )

        self.disconnect_button = QPushButton(
            "Bağlantıyı Kes"
        )

        self.disconnect_button.setStyleSheet(
            "QPushButton:enabled {background-color: #991B1B; color: white;}"
            "QPushButton:disabled {background-color: #334155; color: #94A3B8;}"
        )

        self.refresh_button.clicked.connect(
            self.refresh_ports
        )

        self.connect_button.clicked.connect(
            self.connect_device
        )

        self.disconnect_button.clicked.connect(
            self.disconnect_device
        )

        self.port_combo.currentIndexChanged.connect(
            self.update_controls
        )

        button_layout.addWidget(
            self.refresh_button
        )

        button_layout.addWidget(
            self.connect_button
        )

        button_layout.addWidget(
            self.disconnect_button
        )

        layout.addLayout(button_layout)

        self.connection_message = QLabel(
            "Arduino bağlantısı bekleniyor."
        )

        self.connection_message.setWordWrap(True)

        self.connection_message.setStyleSheet(
            "color: #94A3B8;"
        )

        layout.addWidget(
            self.connection_message
        )

        return card

    def create_device_card(self):

        card, layout = self.create_card(
            "Cihaz Bilgileri"
        )

        grid = QGridLayout()

        grid.setSpacing(12)

        self.status_value = QLabel(
            "Bağlı değil"
        )

        self.device_value = QLabel("-")

        self.version_value = QLabel("-")

        self.port_value = QLabel("-")

        self.baud_value = QLabel("115200")

        fields = [
            ("Bağlantı durumu", self.status_value),
            ("Cihaz adı", self.device_value),
            ("Protokol sürümü", self.version_value),
            ("Seri port", self.port_value),
            ("Baud Rate", self.baud_value)
        ]

        for row, (name, value) in enumerate(fields):

            label = QLabel(name)

            label.setStyleSheet(
                "color: #94A3B8;"
            )

            grid.addWidget(label, row, 0)

            grid.addWidget(value, row, 1)

        grid.setColumnStretch(1, 1)

        layout.addLayout(grid)

        self.ping_button = QPushButton(
            "Bağlantıyı Test Et (PING)"
        )

        self.ping_button.clicked.connect(
            self.test_connection
        )

        layout.addWidget(self.ping_button)

        return card

    def create_application_card(self):

        card, layout = self.create_card(
            "Uygulama Bilgileri"
        )

        grid = QGridLayout()

        grid.setSpacing(10)

        information = [
            ("Uygulama", "AutoTest Studio"),
            ("Sürüm", "1.0.0"),
            ("Platform", "Arduino UNO"),
            ("Arayüz", "Python / PySide6"),
            ("Haberleşme", "USB Serial / JSON"),
            ("Veri tabanı", "SQLite")
        ]

        for row, (name, value) in enumerate(
            information
        ):

            label = QLabel(name)

            label.setStyleSheet(
                "color: #94A3B8;"
            )

            grid.addWidget(label, row, 0)

            grid.addWidget(
                QLabel(value),
                row, 1
            )

        grid.setColumnStretch(1, 1)

        layout.addLayout(grid)

        return card

    def refresh_ports(self):

        if self.busy or self.external_busy:
            return

        previous_port = (
            self.port_combo.currentData()
        )

        self.port_combo.blockSignals(True)

        self.port_combo.clear()

        try:

            ports = (
                self.connection_manager
                .get_available_ports()
            )

            for port in ports:

                self.port_combo.addItem(
                    f"{port['device']} - "
                    f"{port['description']}",
                    port["device"]
                )

            if not ports:

                self.port_combo.addItem(
                    "Seri port bulunamadı",
                    None
                )

            elif previous_port:

                index = self.port_combo.findData(
                    previous_port
                )

                if index >= 0:

                    self.port_combo.setCurrentIndex(
                        index
                    )

        except Exception as error:

            self.port_combo.addItem(
                "Portlar listelenemedi",
                None
            )

            self.connection_message.setText(
                str(error)
            )

        finally:

            self.port_combo.blockSignals(False)

        self.update_controls()

    def select_simulation(self):

        if self.busy or self.external_busy:
            return

        if self.connection_manager.is_hardware_mode:

            self.disconnect_device()

        else:

            self.refresh_status()

    def connect_device(self):

        if self.busy or self.external_busy:
            return

        port = self.port_combo.currentData()

        if not port:

            QMessageBox.warning(
                self,
                "Seri Port",
                "Lütfen bir seri port seçin."
            )

            return

        baudrate = int(
            self.baud_combo.currentText()
        )

        self.connection_message.setText(
            f"{port} üzerinden Arduino'ya "
            "bağlanılıyor..."
        )

        self.start_operation(
            lambda: self.connection_manager.connect(
                port,
                baudrate
            ),
            self.connection_success
        )

    def connection_success(self, response):

        self.connection_message.setText(
            "Arduino bağlantısı başarıyla "
            "doğrulandı."
        )

        self.refresh_status()

        self.emit_connection_state()

    def disconnect_device(self):

        if self.busy or self.external_busy:
            return

        self.connection_message.setText(
            "Bağlantı kapatılıyor..."
        )

        self.start_operation(
            self.connection_manager.disconnect,
            self.disconnect_success
        )

    def disconnect_success(self, result):

        self.connection_message.setText(
            "Bağlantı kapatıldı. "
            "Simülasyon modu aktif."
        )

        self.refresh_status()

        self.emit_connection_state()

    def test_connection(self):

        if self.busy or self.external_busy:
            return

        self.connection_message.setText(
            "PING komutu gönderiliyor..."
        )

        self.start_operation(
            self.connection_manager.ping,
            self.ping_success
        )

    def ping_success(self, response):

        self.connection_message.setText(
            "PONG yanıtı alındı. "
            "Arduino haberleşmesi başarılı."
        )

        self.refresh_status()

        self.emit_connection_state()

    def start_operation(
        self,
        operation,
        success_callback
    ):

        if self.busy or self.external_busy:
            return

        self.busy = True

        self.busy_changed.emit(True)

        self.update_controls()

        self.worker = ConnectionWorker(
            operation,
            self
        )

        self.worker.success.connect(
            success_callback
        )

        self.worker.error.connect(
            self.handle_error
        )

        self.worker.finished.connect(
            self.operation_finished
        )

        self.worker.start()

    def operation_finished(self):

        self.busy = False

        self.busy_changed.emit(False)

        self.refresh_status()

        if self.worker is not None:

            self.worker.deleteLater()

            self.worker = None

    def handle_error(self, message):

        self.connection_message.setText(
            f"Bağlantı hatası: {message}"
        )

        self.refresh_status()

        self.emit_connection_state()

        QMessageBox.critical(
            self,
            "Bağlantı Hatası",
            message
        )

    def emit_connection_state(self):

        self.mode_changed.emit(
            self.connection_manager.mode
        )

        self.connection_changed.emit(
            self.connection_manager.is_connected
        )

    def refresh_status(self):

        status = (
            self.connection_manager.get_status()
        )

        connected = status["connected"]

        hardware_mode = (
            status["mode"] == "hardware"
        )

        self.hardware_radio.setChecked(
            hardware_mode
        )

        self.simulation_radio.setChecked(
            not hardware_mode
        )

        if connected:

            self.status_value.setText(
                "Bağlı ve doğrulandı"
            )

            self.status_value.setStyleSheet(
                "color: #4ADE80;"
                "font-weight: bold;"
            )

        else:

            self.status_value.setText(
                "Bağlı değil"
            )

            self.status_value.setStyleSheet(
                "color: #F87171;"
                "font-weight: bold;"
            )

        if hardware_mode:

            self.mode_status.setText(
                "Aktif mod: Gerçek Donanım"
                if connected
                else "Donanım bağlantısı doğrulanamadı"
            )

            self.mode_status.setStyleSheet(
                "color: #4ADE80;"
                "font-weight: bold;"
                if connected
                else "color: #F87171;"
                "font-weight: bold;"
            )

        else:

            self.mode_status.setText(
                "Aktif mod: Simülasyon"
            )

            self.mode_status.setStyleSheet(
                "color: #FBBF24;"
                "font-weight: bold;"
            )

        self.device_value.setText(
            str(status["device"] or "-")
        )

        self.version_value.setText(
            str(status["version"] or "-")
        )

        self.port_value.setText(
            str(status["port"] or "-")
        )

        self.baud_value.setText(
            str(status["baudrate"])
        )

        self.update_controls()

    def set_external_busy(self, busy):

        self.external_busy = busy

        self.update_controls()

    def update_controls(self, *args):

        if not hasattr(self, "ping_button"):
            return

        locked = (
            self.busy or self.external_busy
        )

        connected = (
            self.connection_manager.is_connected
        )

        port_open = (
            self.connection_manager
            .serial_client.is_connected
        )

        hardware_selected = (
            self.hardware_radio.isChecked()
        )

        port_available = (
            self.port_combo.currentData()
            is not None
        )

        self.simulation_radio.setEnabled(
            not locked
        )

        self.hardware_radio.setEnabled(
            not locked
        )

        self.port_combo.setEnabled(
            not locked
            and hardware_selected
            and not port_open
        )

        self.baud_combo.setEnabled(
            not locked
            and hardware_selected
            and not port_open
        )

        self.refresh_button.setEnabled(
            not locked and not port_open
        )

        self.connect_button.setEnabled(
            not locked
            and hardware_selected
            and port_available
            and not port_open
        )

        self.disconnect_button.setEnabled(
            not locked and port_open
        )

        self.ping_button.setEnabled(
            not locked and port_open
        )

    def shutdown(self):

        if self.worker and self.worker.isRunning():

            self.worker.wait()

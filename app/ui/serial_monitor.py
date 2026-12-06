
from datetime import datetime

from PySide6.QtCore import QTimer
from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QFrame,
    QComboBox,
    QPushButton,
    QPlainTextEdit,
    QLineEdit,
    QMessageBox
)

from app.communication.serial_client import SerialClient


class SerialMonitor(QWidget):

    def __init__(self):
        super().__init__()

        self.client = SerialClient()

        self.sent_count = 0
        self.received_count = 0

        self.init_ui()

        self.timer = QTimer(self)
        self.timer.setInterval(50)

        self.timer.timeout.connect(
            self.read_serial_data
        )

        self.refresh_ports()

        self.add_log(
            "SİSTEM",
            "Seri port izleyici başlatıldı."
        )

    def init_ui(self):

        layout = QVBoxLayout(self)
        layout.setContentsMargins(30, 25, 30, 25)
        layout.setSpacing(15)

        title = QLabel("Seri Port İzleyici")
        title.setStyleSheet(
            "font-size: 30px; font-weight: bold;"
        )

        subtitle = QLabel(
            "Arduino bağlantısını ve haberleşmeyi yönetin."
        )

        subtitle.setStyleSheet("color: #94A3B8;")

        layout.addWidget(title)
        layout.addWidget(subtitle)

        # Bağlantı ayarları
        connection_card = QFrame()
        connection_card.setObjectName("card")

        connection_layout = QVBoxLayout(
            connection_card
        )

        connection_layout.setContentsMargins(
            20, 15, 20, 15
        )

        connection_title = QLabel(
            "Bağlantı Ayarları"
        )

        connection_title.setStyleSheet(
            "font-size: 18px; font-weight: bold;"
        )

        connection_layout.addWidget(
            connection_title
        )

        settings_layout = QHBoxLayout()

        settings_layout.addWidget(
            QLabel("Seri Port:")
        )

        self.port_combo = QComboBox()

        settings_layout.addWidget(
            self.port_combo, 1
        )

        settings_layout.addWidget(
            QLabel("Baud Rate:")
        )

        self.baud_combo = QComboBox()

        self.baud_combo.addItems([
            "9600",
            "19200",
            "38400",
            "57600",
            "115200"
        ])

        self.baud_combo.setCurrentText(
            "115200"
        )

        settings_layout.addWidget(
            self.baud_combo
        )

        connection_layout.addLayout(
            settings_layout
        )

        # Bağlantı butonları
        buttons_layout = QHBoxLayout()

        self.refresh_button = QPushButton(
            "Portları Yenile"
        )

        self.connect_button = QPushButton(
            "Bağlan"
        )

        self.disconnect_button = QPushButton(
            "Bağlantıyı Kes"
        )

        self.disconnect_button.setEnabled(False)

        self.refresh_button.clicked.connect(
            self.refresh_ports
        )

        self.connect_button.clicked.connect(
            self.connect_device
        )

        self.disconnect_button.clicked.connect(
            self.disconnect_device
        )

        buttons_layout.addWidget(
            self.refresh_button
        )

        buttons_layout.addWidget(
            self.connect_button
        )

        buttons_layout.addWidget(
            self.disconnect_button
        )

        connection_layout.addLayout(
            buttons_layout
        )

        self.connection_status = QLabel(
            "Bağlantı yok"
        )

        self.connection_status.setStyleSheet(
            "color: #F87171; font-weight: bold;"
        )

        connection_layout.addWidget(
            self.connection_status
        )

        layout.addWidget(connection_card)

        # Haberleşme istatistikleri
        stats_layout = QHBoxLayout()

        sent_card, self.sent_label = self.create_card(
            "Gönderilen Mesaj",
            "#38BDF8"
        )

        received_card, self.received_label = (
            self.create_card(
                "Alınan Mesaj",
                "#4ADE80"
            )
        )

        stats_layout.addWidget(sent_card)
        stats_layout.addWidget(received_card)

        layout.addLayout(stats_layout)

        # Seri port kayıtları
        log_title = QLabel(
            "Haberleşme Kayıtları"
        )

        log_title.setStyleSheet(
            "font-size: 18px; font-weight: bold;"
        )

        layout.addWidget(log_title)

        self.log_area = QPlainTextEdit()
        self.log_area.setReadOnly(True)

        self.log_area.setMaximumBlockCount(2000)

        self.log_area.setStyleSheet("""
            background-color: #020617;
            color: #CBD5E1;
            font-family: Consolas;
            font-size: 13px;
            border: 1px solid #334155;
            border-radius: 8px;
            padding: 10px;
        """)

        layout.addWidget(self.log_area, 1)

        # Mesaj gönderme alanı
        command_layout = QHBoxLayout()

        self.command_input = QLineEdit()

        self.command_input.setPlaceholderText(
            "Gönderilecek komutu yazın..."
        )

        self.command_input.setEnabled(False)

        self.send_button = QPushButton(
            "Gönder"
        )

        self.send_button.setEnabled(False)

        self.send_button.clicked.connect(
            self.send_command
        )

        self.command_input.returnPressed.connect(
            self.send_command
        )

        command_layout.addWidget(
            self.command_input, 1
        )

        command_layout.addWidget(
            self.send_button
        )

        layout.addLayout(command_layout)

        self.clear_button = QPushButton(
            "Kayıtları Temizle"
        )

        self.clear_button.clicked.connect(
            self.clear_logs
        )

        layout.addWidget(self.clear_button)

    def create_card(self, title, color):

        card = QFrame()
        card.setObjectName("card")

        layout = QVBoxLayout(card)
        layout.setContentsMargins(20, 10, 20, 10)

        title_label = QLabel(title)

        title_label.setStyleSheet(
            "color: #94A3B8;"
        )

        value_label = QLabel("0")

        value_label.setStyleSheet(
            f"color: {color};"
            "font-size: 30px;"
            "font-weight: bold;"
        )

        layout.addWidget(title_label)
        layout.addWidget(value_label)

        return card, value_label

    def refresh_ports(self):

        self.port_combo.clear()

        ports = self.client.get_available_ports()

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

            self.connect_button.setEnabled(False)

            self.add_log(
                "SİSTEM",
                "Kullanılabilir seri port bulunamadı."
            )

        else:

            self.connect_button.setEnabled(True)

            self.add_log(
                "SİSTEM",
                f"{len(ports)} seri port bulundu."
            )

    def connect_device(self):

        port = self.port_combo.currentData()

        if not port:
            return

        baudrate = int(
            self.baud_combo.currentText()
        )

        try:

            self.client.connect(
                port,
                baudrate
            )

            self.set_connection_state(True)

            self.connection_status.setText(
                f"Port açık: {port} | {baudrate} baud"
            )

            self.add_log(
                "SİSTEM",
                f"{port} seri portu açıldı."
            )

            self.timer.start()

        except Exception as error:

            self.add_log(
                "HATA",
                str(error)
            )

            QMessageBox.critical(
                self,
                "Bağlantı Hatası",
                str(error)
            )

    def disconnect_device(self):

        self.timer.stop()

        try:

            self.client.disconnect()

        except Exception as error:

            self.add_log(
                "HATA",
                str(error)
            )

        finally:

            self.set_connection_state(False)

            self.add_log(
                "SİSTEM",
                "Seri port bağlantısı kapatıldı."
            )

    def set_connection_state(self, connected):

        self.port_combo.setEnabled(
            not connected
        )

        self.baud_combo.setEnabled(
            not connected
        )

        self.refresh_button.setEnabled(
            not connected
        )

        self.connect_button.setEnabled(
            not connected
            and self.port_combo.currentData() is not None
        )

        self.disconnect_button.setEnabled(
            connected
        )

        self.command_input.setEnabled(
            connected
        )

        self.send_button.setEnabled(
            connected
        )

        if connected:

            self.connection_status.setStyleSheet(
                "color: #4ADE80; font-weight: bold;"
            )

        else:

            self.connection_status.setText(
                "Bağlantı yok"
            )

            self.connection_status.setStyleSheet(
                "color: #F87171; font-weight: bold;"
            )

    def send_command(self):

        message = self.command_input.text().strip()

        if not message:
            return

        try:

            self.client.send(message)

            self.sent_count += 1

            self.sent_label.setText(
                str(self.sent_count)
            )

            self.add_log(
                "GÖNDERİLEN",
                message
            )

            self.command_input.clear()

        except Exception as error:

            self.add_log(
                "HATA",
                str(error)
            )

            self.disconnect_device()

    def read_serial_data(self):

        try:

            messages = self.client.read_messages()

            for message in messages:

                self.received_count += 1

                self.received_label.setText(
                    str(self.received_count)
                )

                self.add_log(
                    "ALINAN",
                    message
                )

        except Exception as error:

            self.add_log(
                "HATA",
                str(error)
            )

            self.disconnect_device()

    def add_log(self, category, message):

        timestamp = datetime.now().strftime(
            "%H:%M:%S"
        )

        self.log_area.appendPlainText(
            f"[{timestamp}] [{category}] {message}"
        )

    def clear_logs(self):

        self.log_area.clear()

    def shutdown(self):

        self.timer.stop()
        self.client.disconnect()

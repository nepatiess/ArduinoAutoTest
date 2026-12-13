from datetime import datetime
from PySide6.QtCore import Signal, QObject
from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel,
                               QPlainTextEdit, QPushButton)


class SerialEvents(QObject):
    message = Signal(str, str)


class SerialMonitor(QWidget):
    """Passive monitor: never consumes bytes from the shared port."""

    def __init__(self, connection_manager):
        super().__init__()
        self.manager = connection_manager
        self.sent_count = 0
        self.received_count = 0
        self.events = SerialEvents(self)
        self.events.message.connect(self.add_log)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 14, 24, 14)
        layout.setSpacing(10)
        title = QLabel("Seri Port İzleyici")
        title.setStyleSheet("font-size: 30px; font-weight: bold;")
        layout.addWidget(QLabel("Bağlantıyı Ayarlar sayfasından yönetin. Otomatik JSON trafiği burada gösterilir."))
        self.status = QLabel()
        layout.addWidget(self.status)
        self.counts = QLabel()
        layout.addWidget(self.counts)
        self.log_area = QPlainTextEdit()
        self.log_area.setReadOnly(True)
        self.log_area.setPlaceholderText("Gerçek seri haberleşme başladığında JSON kayıtları burada görünecek.")
        self.log_area.setMaximumBlockCount(2000)
        self.log_area.setStyleSheet("background-color: #020617; color: #CBD5E1; font-family: Consolas;")
        layout.addWidget(self.log_area, 1)
        clear = QPushButton("Kayıtları Temizle")
        clear.clicked.connect(self.clear_logs)
        layout.addWidget(clear)
        # Observe the existing client methods without introducing another reader.
        client = self.manager.serial_client
        self.original_send = client.send
        self.original_read = client.read_messages
        client.send = self.observe_send
        client.read_messages = self.observe_read
        self.refresh_status()
        self.update_counts()

    def observe_send(self, message):
        try:
            result = self.original_send(message)
        except Exception as error:
            self.events.message.emit("HATA", str(error))
            raise
        self.events.message.emit("GÖNDERİLEN", message)
        return result

    def observe_read(self):
        try:
            messages = self.original_read()
        except Exception as error:
            self.events.message.emit("HATA", str(error))
            raise
        for message in messages:
            self.events.message.emit("ALINAN", message)
        return messages

    def add_log(self, category, message):
        if category == "GÖNDERİLEN":
            self.sent_count += 1
        elif category == "ALINAN":
            self.received_count += 1
        self.update_counts()
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.log_area.appendPlainText(f"[{timestamp}] [{category}] {message}")

    def update_counts(self):
        self.counts.setText(f"Gönderilen: {self.sent_count} | Alınan: {self.received_count}")

    def refresh_status(self):
        status = self.manager.get_status()
        self.status.setText(f"Bağlı: {status['port']} | {status['baudrate']} baud"
                            if status['connected'] else ("Simülasyon modu: seri port trafiği üretilmez." if status['mode'] == "simulation" else "Doğrulanmış bağlantı yok"))

    def clear_logs(self):
        self.log_area.clear()
        self.sent_count = self.received_count = 0
        self.update_counts()

    def shutdown(self):
        client = self.manager.serial_client
        client.send = self.original_send
        client.read_messages = self.original_read

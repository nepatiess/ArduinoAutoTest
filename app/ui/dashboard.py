from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QFrame,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QHeaderView,
    QAbstractItemView
)
from PySide6.QtCore import Qt


class Dashboard(QWidget):

    def __init__(self):
        super().__init__()
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(30, 25, 30, 25)
        layout.setSpacing(20)

        # Sayfa başlığı
        title = QLabel("Dashboard")
        title.setStyleSheet(
            "font-size: 30px; font-weight: bold;"
        )

        subtitle = QLabel(
            "Donanım Test ve Tanılama Paneli"
        )
        subtitle.setStyleSheet("color: #94A3B8;")

        layout.addWidget(title)
        layout.addWidget(subtitle)

        # İstatistik kartları
        cards_layout = QHBoxLayout()
        cards_layout.setSpacing(15)

        total_card, self.total_label = self.create_card(
            "Toplam Test", "0", "#38BDF8"
        )

        passed_card, self.passed_label = self.create_card(
            "Başarılı", "0", "#4ADE80"
        )

        failed_card, self.failed_label = self.create_card(
            "Başarısız", "0", "#F87171"
        )

        cards_layout.addWidget(total_card)
        cards_layout.addWidget(passed_card)
        cards_layout.addWidget(failed_card)

        layout.addLayout(cards_layout)

        # Donanım test tablosu
        table_title = QLabel("Donanım Test Durumu")
        table_title.setStyleSheet(
            "font-size: 18px; font-weight: bold;"
        )
        layout.addWidget(table_title)

        self.table = QTableWidget(5, 4)

        self.table.setHorizontalHeaderLabels([
            "Test Adı",
            "Beklenen Değer",
            "Ölçülen Değer",
            "Durum"
        ])

        test_names = [
            "Dijital Giriş",
            "Dijital Çıkış",
            "Analog Giriş",
            "PWM Çıkışı",
            "I2C Haberleşmesi"
        ]

        for row, name in enumerate(test_names):
            self.table.setItem(
                row, 0, QTableWidgetItem(name)
            )
            self.table.setItem(
                row, 1, QTableWidgetItem("-")
            )
            self.table.setItem(
                row, 2, QTableWidgetItem("-")
            )
            self.table.setItem(
                row, 3, QTableWidgetItem("Bekliyor")
            )

            self.table.setRowHeight(row, 45)

        self.table.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.Stretch
        )

        self.table.verticalHeader().setVisible(False)

        self.table.setEditTriggers(
            QAbstractItemView.EditTrigger.NoEditTriggers
        )

        self.table.setAlternatingRowColors(True)

        layout.addWidget(self.table, 1)

        # Test başlatma butonu
        self.run_button = QPushButton("Tüm Testleri Başlat")
        self.run_button.setMinimumHeight(45)

        # Test motoru eklenene kadar pasif
        self.run_button.setEnabled(False)

        layout.addWidget(self.run_button)

    def create_card(self, title, value, color):
        card = QFrame()
        card.setObjectName("card")
        card.setMinimumHeight(120)

        layout = QVBoxLayout(card)
        layout.setContentsMargins(20, 15, 20, 15)

        title_label = QLabel(title)
        title_label.setStyleSheet(
            "color: #94A3B8; font-size: 14px;"
        )

        value_label = QLabel(value)
        value_label.setStyleSheet(
            f"color: {color};"
            "font-size: 36px;"
            "font-weight: bold;"
        )

        layout.addWidget(title_label)
        layout.addWidget(value_label)

        return card, value_label
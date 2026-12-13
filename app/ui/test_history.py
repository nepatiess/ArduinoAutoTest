
import csv

from datetime import datetime

from PySide6.QtGui import QColor

from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QFrame,
    QComboBox,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QHeaderView,
    QAbstractItemView,
    QMessageBox,
    QFileDialog
)

from app.core.test_engine import TestEngine


class TestHistory(QWidget):

    def __init__(self, database):
        super().__init__()

        self.database = database
        self.current_results = []

        self.init_ui()
        self.refresh_history()

    def init_ui(self):

        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 14, 24, 14)
        layout.setSpacing(10)

        title = QLabel("Test Geçmişi")
        title.setStyleSheet(
            "font-size: 30px; font-weight: bold;"
        )

        subtitle = QLabel(
            "Gerçekleştirilen testleri inceleyin ve raporlayın."
        )

        subtitle.setStyleSheet("color: #94A3B8;")

        layout.addWidget(subtitle)

        # İstatistik kartları
        cards_layout = QHBoxLayout()

        total_card, self.total_label = self.create_card(
            "Toplam Test", "#38BDF8"
        )

        passed_card, self.passed_label = self.create_card(
            "Başarılı", "#4ADE80"
        )

        failed_card, self.failed_label = self.create_card(
            "Başarısız", "#F87171"
        )

        rate_card, self.rate_label = self.create_card(
            "Başarı Oranı", "#38BDF8"
        )

        for card in (
            total_card,
            passed_card,
            failed_card,
            rate_card
        ):
            cards_layout.addWidget(card)

        layout.addLayout(cards_layout)

        # Filtreleme alanı
        filter_card = QFrame()
        filter_card.setObjectName("card")

        filter_layout = QHBoxLayout(filter_card)

        self.test_combo = QComboBox()

        self.test_combo.addItem(
            "Tüm Testler", None
        )

        for test_id, name in TestEngine.TEST_NAMES.items():

            self.test_combo.addItem(
                name, test_id
            )

        self.status_combo = QComboBox()

        self.status_combo.addItem(
            "Tüm Durumlar", None
        )

        self.status_combo.addItem(
            "Başarılı", True
        )

        self.status_combo.addItem(
            "Başarısız", False
        )

        self.source_combo = QComboBox()

        self.source_combo.addItem(
            "Tüm Kaynaklar", None
        )

        self.source_combo.addItem(
            "Simülasyon", "simulation"
        )

        self.source_combo.addItem(
            "Gerçek Donanım", "hardware"
        )

        filter_layout.addWidget(QLabel("Test:"))
        filter_layout.addWidget(self.test_combo, 1)

        filter_layout.addWidget(QLabel("Durum:"))
        filter_layout.addWidget(self.status_combo, 1)

        filter_layout.addWidget(QLabel("Kaynak:"))
        filter_layout.addWidget(self.source_combo, 1)

        layout.addWidget(filter_card)

        # Test sonuçları tablosu
        self.table = QTableWidget(0, 8)

        self.table.setHorizontalHeaderLabels([
            "Tarih",
            "Test Adı",
            "Beklenen",
            "Ölçülen",
            "Süre (ms)",
            "Durum",
            "Kaynak",
            "Açıklama"
        ])

        self.table.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.Stretch
        )

        header = self.table.horizontalHeader()
        for column, width in enumerate((132, 145, 105, 105, 90, 105, 110)):
            header.setSectionResizeMode(column, QHeaderView.ResizeMode.Interactive)
            self.table.setColumnWidth(column, width)
        header.setSectionResizeMode(7, QHeaderView.ResizeMode.Stretch)
        self.table.setWordWrap(True)
        self.table.verticalHeader().setVisible(False)

        self.table.setAlternatingRowColors(True)

        self.table.setEditTriggers(
            QAbstractItemView.EditTrigger.NoEditTriggers
        )

        layout.addWidget(self.table, 1)

        self.record_label = QLabel(
            "Gösterilen kayıt: 0"
        )

        layout.addWidget(self.record_label)

        # İşlem butonları
        buttons_layout = QHBoxLayout()

        refresh_button = QPushButton("Yenile")

        export_button = QPushButton(
            "CSV Dışa Aktar"
        )

        clear_button = QPushButton(
            "Geçmişi Temizle"
        )

        clear_button.setStyleSheet("""
            QPushButton {
                background-color: #B91C1C;
            }

            QPushButton:hover {
                background-color: #991B1B;
            }
        """)

        refresh_button.clicked.connect(
            self.refresh_history
        )

        export_button.clicked.connect(
            self.export_csv
        )

        clear_button.clicked.connect(
            self.clear_history
        )

        buttons_layout.addWidget(refresh_button)
        buttons_layout.addWidget(export_button)
        buttons_layout.addWidget(clear_button)

        layout.addLayout(buttons_layout)

        self.test_combo.currentIndexChanged.connect(
            self.refresh_history
        )

        self.status_combo.currentIndexChanged.connect(
            self.refresh_history
        )

        self.source_combo.currentIndexChanged.connect(
            self.refresh_history
        )

    def create_card(self, title, color):

        card = QFrame()
        card.setObjectName("card")

        layout = QVBoxLayout(card)
        layout.setContentsMargins(15, 15, 15, 15)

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

    def refresh_history(self):

        self.current_results = self.database.get_results(
            test_id=self.test_combo.currentData(),
            passed=self.status_combo.currentData(),
            source=self.source_combo.currentData()
        )

        self.table.setRowCount(
            len(self.current_results)
        )

        for row, result in enumerate(
            self.current_results
        ):

            date = datetime.fromisoformat(
                result["created_at"]
            ).strftime("%d.%m.%Y %H:%M:%S")

            status = (
                "BAŞARILI"
                if result["passed"]
                else "BAŞARISIZ"
            )

            source = (
                "Simülasyon"
                if result["source"] == "simulation"
                else "Gerçek Donanım"
            )

            values = [
                date,
                result["test_name"],
                result["expected"],
                result["measured"],
                f"{result['duration_ms']:.3f}",
                status,
                source,
                result["message"] or ""
            ]

            for column, value in enumerate(values):

                item = QTableWidgetItem(str(value))
                item.setToolTip(str(value))

                if column == 5:

                    item.setForeground(
                        QColor(
                            "#4ADE80"
                            if result["passed"]
                            else "#F87171"
                        )
                    )

                self.table.setItem(
                    row, column, item
                )

            self.table.setRowHeight(row, 48)

        self.record_label.setText(
            f"Gösterilen kayıt: "
            f"{len(self.current_results)}"
        )

        self.update_statistics()

    def update_statistics(self):

        results = self.current_results

        total = len(results)

        passed = sum(
            1 for result in results
            if result["passed"]
        )

        failed = total - passed

        rate = (
            passed / total * 100
            if total > 0 else 0
        )

        self.total_label.setText(str(total))
        self.passed_label.setText(str(passed))
        self.failed_label.setText(str(failed))
        self.rate_label.setText(f"%{rate:.1f}")

    def export_csv(self):

        if not self.current_results:

            QMessageBox.warning(
                self,
                "Kayıt Bulunamadı",
                "Dışa aktarılacak test sonucu bulunmuyor."
            )

            return

        filename, _ = QFileDialog.getSaveFileName(
            self,
            "Test Sonuçlarını Kaydet",
            "test_sonuclari.csv",
            "CSV Dosyası (*.csv)"
        )

        if not filename:
            return

        if not filename.lower().endswith(".csv"):
            filename += ".csv"

        try:

            with open(
                filename,
                "w",
                newline="",
                encoding="utf-8-sig"
            ) as file:

                writer = csv.writer(
                    file,
                    delimiter=";"
                )

                writer.writerow([
                    "Oturum ID",
                    "Tarih",
                    "Test Adı",
                    "Beklenen Değer",
                    "Ölçülen Değer",
                    "Süre (ms)",
                    "Durum",
                    "Kaynak",
                    "Açıklama"
                ])

                for result in self.current_results:

                    writer.writerow([
                        result["session_id"],
                        result["created_at"],
                        result["test_name"],
                        result["expected"],
                        result["measured"],
                        result["duration_ms"],
                        "Başarılı"
                        if result["passed"]
                        else "Başarısız",
                        result["source"],
                        result["message"]
                    ])

            QMessageBox.information(
                self,
                "Dışa Aktarma Başarılı",
                "Test sonuçları CSV olarak kaydedildi."
            )

        except Exception as error:

            QMessageBox.critical(
                self,
                "Dosya Hatası",
                str(error)
            )

    def clear_history(self):

        answer = QMessageBox.question(
            self,
            "Geçmişi Temizle",
            "Filtrelerden bağımsız olarak bütün test "
            "kayıtları kalıcı olarak silinecek.\n"
            "Devam etmek istiyor musunuz?",
            QMessageBox.StandardButton.Yes
            | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )

        if answer == QMessageBox.StandardButton.Yes:

            self.database.clear_history()
            self.refresh_history()

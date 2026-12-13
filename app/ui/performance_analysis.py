
from pathlib import Path
from datetime import datetime

import pyqtgraph as pg
import pyqtgraph.exporters

from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QGridLayout,
    QLabel,
    QFrame,
    QComboBox,
    QPushButton,
    QScrollArea,
    QFileDialog,
    QMessageBox
)

from app.analysis.performance_analyzer import (
    PerformanceAnalyzer
)


class PerformanceAnalysis(QWidget):

    SHORT_NAMES = {
        "DIGITAL_INPUT": "Dijital G.",
        "DIGITAL_OUTPUT": "Dijital Ç.",
        "ANALOG_INPUT": "Analog",
        "PWM_OUTPUT": "PWM",
        "I2C": "I2C"
    }

    def __init__(self, database):
        super().__init__()

        self.database = database
        self.analyzer = PerformanceAnalyzer()
        self.results = []
        self.cards = {}
        self.plots = {}

        self.init_ui()
        self.refresh_analysis()

    def init_ui(self):

        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)

        content = QWidget()

        layout = QVBoxLayout(content)
        layout.setContentsMargins(24, 14, 24, 14)
        layout.setSpacing(10)

        # Sayfa başlığı
        title = QLabel("Performans Analizi")
        title.setStyleSheet(
            "font-size: 30px; font-weight: bold;"
        )

        subtitle = QLabel(
            "Test sonuçlarını istatistiksel olarak değerlendirin."
        )

        subtitle.setStyleSheet("color: #94A3B8;")

        layout.addWidget(subtitle)

        # Veri kaynağı ve işlem butonları
        filter_card = QFrame()
        filter_card.setObjectName("card")

        filter_layout = QHBoxLayout(filter_card)

        self.source_combo = QComboBox()

        self.source_combo.addItem(
            "Simülasyon", "simulation"
        )

        self.source_combo.addItem(
            "Gerçek Donanım", "hardware"
        )

        refresh_button = QPushButton(
            "Verileri Yenile"
        )

        export_button = QPushButton(
            "Grafikleri Kaydet"
        )

        refresh_button.clicked.connect(
            self.refresh_analysis
        )

        export_button.clicked.connect(
            self.export_graphs
        )

        filter_layout.addWidget(
            QLabel("Veri kaynağı:")
        )

        filter_layout.addWidget(
            self.source_combo, 1
        )

        filter_layout.addWidget(refresh_button)
        filter_layout.addWidget(export_button)

        layout.addWidget(filter_card)

        scope_card = QFrame()
        scope_card.setObjectName("card")
        scope_layout = QHBoxLayout(scope_card)
        self.scope_combo = QComboBox()
        self.scope_combo.addItem("Tüm test geçmişi", "all")
        self.scope_combo.addItem("Son test oturumu", "latest")
        self.scope_combo.addItem("Belirli bir test oturumu", "specific")
        self.session_combo = QComboBox()
        self.session_combo.setEnabled(False)
        scope_layout.addWidget(QLabel("Test kapsamı:"))
        scope_layout.addWidget(self.scope_combo, 1)
        scope_layout.addWidget(self.session_combo, 2)
        layout.addWidget(scope_card)
        self.scope_combo.currentIndexChanged.connect(self.refresh_analysis)
        self.session_combo.currentIndexChanged.connect(self.refresh_analysis)

        self.source_label = QLabel()

        self.source_label.setWordWrap(True)

        self.source_label.setStyleSheet(
            "color: #FBBF24;"
        )

        layout.addWidget(self.source_label)

        # İstatistik kartları
        cards_layout = QGridLayout()
        cards_layout.setSpacing(10)

        card_definitions = [
            ("total", "Toplam Test", "#38BDF8"),
            ("success", "Başarı Oranı", "#4ADE80"),
            ("average", "Ortalama Süre", "#38BDF8"),
            ("failed", "Başarısız Test", "#F87171"),
            ("minimum", "Minimum Süre", "#A78BFA"),
            ("maximum", "Maksimum Süre", "#FBBF24")
        ]

        for index, definition in enumerate(
            card_definitions
        ):

            key, name, color = definition

            card, label = self.create_card(
                name, color
            )

            self.cards[key] = label

            cards_layout.addWidget(
                card,
                index // 3,
                index % 3
            )

        layout.addLayout(cards_layout)

        # Grafik alanı
        graphs_layout = QGridLayout()
        graphs_layout.setSpacing(12)

        graph_definitions = [
            (
                "distribution",
                "Test Başarı Dağılımı",
                0, 0, 1, 1
            ),
            (
                "duration",
                "Ortalama Test Süreleri",
                0, 1, 1, 1
            ),
            (
                "analog",
                "Analog Giriş Ölçümleri",
                1, 0, 1, 1
            ),
            (
                "pwm",
                "PWM Görev Döngüsü",
                1, 1, 1, 1
            ),
            (
                "success",
                "Test Türüne Göre Başarı Oranı",
                2, 0, 1, 2
            )
        ]

        for definition in graph_definitions:

            key, name, row, col, rs, cs = definition

            card, plot = self.create_graph_card(
                name
            )

            self.plots[key] = plot

            graphs_layout.addWidget(
                card, row, col, rs, cs
            )

        layout.addLayout(graphs_layout)

        # Ölçüm istatistikleri
        stats_card = QFrame()
        stats_card.setObjectName("card")

        stats_layout = QVBoxLayout(stats_card)

        stats_title = QLabel(
            "Ölçüm Doğruluğu ve Kararlılık"
        )

        stats_title.setStyleSheet(
            "font-size: 18px; font-weight: bold;"
        )

        self.analog_stats_label = QLabel()
        self.analog_stats_label.setWordWrap(True)

        self.pwm_stats_label = QLabel()
        self.pwm_stats_label.setWordWrap(True)

        self.i2c_stats_label = QLabel()
        self.i2c_stats_label.setWordWrap(True)

        stats_layout.addWidget(stats_title)
        stats_layout.addWidget(self.analog_stats_label)
        stats_layout.addWidget(self.pwm_stats_label)
        stats_layout.addWidget(self.i2c_stats_label)

        layout.addWidget(stats_card)
        layout.addStretch()

        scroll.setWidget(content)
        main_layout.addWidget(scroll)

        self.source_combo.currentIndexChanged.connect(
            self.refresh_analysis
        )

    def create_card(self, title, color):

        card = QFrame()
        card.setObjectName("card")

        layout = QVBoxLayout(card)
        layout.setContentsMargins(12, 9, 12, 9)

        title_label = QLabel(title)

        title_label.setStyleSheet(
            "color: #94A3B8;"
        )

        value_label = QLabel("0")

        value_label.setStyleSheet(
            f"color: {color};"
            "font-size: 27px;"
            "font-weight: bold;"
        )

        layout.addWidget(title_label)
        layout.addWidget(value_label)

        return card, value_label

    def create_graph_card(self, title):

        card = QFrame()
        card.setObjectName("card")

        layout = QVBoxLayout(card)

        title_label = QLabel(title)

        title_label.setStyleSheet(
            "font-size: 16px; font-weight: bold;"
        )

        plot = pg.PlotWidget(
            background="#1E293B"
        )

        plot.setMinimumHeight(210)

        plot.showGrid(
            x=False,
            y=True,
            alpha=0.2
        )

        plot.setMenuEnabled(False)

        for axis_name in ("left", "bottom"):

            axis = plot.getAxis(axis_name)

            axis.enableAutoSIPrefix(False)
            axis.setTextPen(
                pg.mkPen("#CBD5E1")
            )

            axis.setPen(
                pg.mkPen("#64748B")
            )

        layout.addWidget(title_label)
        layout.addWidget(plot)

        return card, plot

    def reset_plot(self, plot):

        plot.clear()

        plot.getPlotItem().setTitle("")

        legend = plot.getPlotItem().legend

        if legend is not None:
            legend.clear()

        plot.getAxis("bottom").setTicks(None)

        plot.setLabel("bottom", "")
        plot.setLabel("left", "")

        plot.setLimits(yMin=None, yMax=None)
        plot.enableAutoRange()

    def show_empty_plot(self, plot):

        self.reset_plot(plot)

        plot.getPlotItem().setTitle(
            "Henüz veri bulunmuyor",
            color="#94A3B8",
            size="11pt"
        )

    def refresh_analysis(self):

        source = self.source_combo.currentData()

        sessions = self.database.get_sessions(source)
        scope = self.scope_combo.currentData()
        previous = self.session_combo.currentData()
        blocked = self.session_combo.blockSignals(True)
        self.session_combo.clear()
        for session in sessions:
            sid = session["session_id"]
            label = f"{session['started_at'].replace('T', ' ')} | {session['total']} test | {sid[:8]}"
            self.session_combo.addItem(label, sid)
        index = self.session_combo.findData(previous)
        if index >= 0:
            self.session_combo.setCurrentIndex(index)
        self.session_combo.blockSignals(blocked)
        self.session_combo.setEnabled(scope == "specific" and bool(sessions))
        session_id = None
        if scope == "latest" and sessions:
            session_id = sessions[0]["session_id"]
        elif scope == "specific":
            session_id = self.session_combo.currentData()
        self.results = self.database.get_results(source=source, session_id=session_id)
        self.active_scope = scope
        self.active_session = session_id

        if source == "simulation":

            self.source_label.setText(
                "SİMÜLASYON VERİLERİ: "
                "Bu sonuçlar gerçek Arduino ölçümü değildir. "
                "Süreler simülatörün çalışma süresini gösterir."
            )

        else:

            self.source_label.setText(
                "GERÇEK DONANIM VERİLERİ: "
                "Arduino üzerinden alınan test sonuçları."
            )

        self.source_label.setText(self.source_label.text() + " | " + self.scope_combo.currentText())

        summary = self.analyzer.calculate_summary(
            self.results
        )

        grouped = self.analyzer.calculate_by_test(
            self.results
        )

        self.update_cards(summary)

        self.draw_distribution(summary)
        self.draw_duration(grouped)
        self.draw_success_rate(grouped)

        self.draw_measurements(
            "analog",
            "ANALOG_INPUT",
            "Gerilim (V)",
            0.05,
            "#38BDF8"
        )

        self.draw_measurements(
            "pwm",
            "PWM_OUTPUT",
            "Görev Döngüsü (%)",
            2.0,
            "#A78BFA"
        )

        self.update_measurement_statistics(
            grouped
        )

    def update_cards(self, summary):

        self.cards["total"].setText(
            str(summary["total"])
        )

        self.cards["failed"].setText(
            str(summary["failed"])
        )

        self.cards["success"].setText(
            f"%{summary['success_rate']:.1f}"
            if summary["total"] else "-"
        )

        duration_keys = {
            "average": "average_duration",
            "minimum": "min_duration",
            "maximum": "max_duration"
        }

        for card_key, summary_key in duration_keys.items():

            self.cards[card_key].setText(
                f"{summary[summary_key]:.3f} ms"
                if summary["total"] else "-"
            )

    def draw_distribution(self, summary):

        plot = self.plots["distribution"]

        if not summary["total"]:

            self.show_empty_plot(plot)
            return

        self.reset_plot(plot)

        bar = pg.BarGraphItem(
            x=[0, 1],
            height=[
                summary["passed"],
                summary["failed"]
            ],
            width=0.55,
            brushes=[
                pg.mkBrush("#4ADE80"),
                pg.mkBrush("#F87171")
            ]
        )

        plot.addItem(bar)

        plot.getAxis("bottom").setTicks([
            [
                (0, "Başarılı"),
                (1, "Başarısız")
            ]
        ])

        plot.setLabel("left", "Test Sayısı", color="#CBD5E1")

        self.label_bars(plot, [0, 1], [summary["passed"], summary["failed"]], "{:.0f}")
        plot.setLimits(yMin=0)
        plot.setYRange(0, max(summary["passed"], summary["failed"]) * 1.2, padding=0)

    def draw_duration(self, grouped):

        plot = self.plots["duration"]

        if not grouped:

            self.show_empty_plot(plot)
            return

        self.reset_plot(plot)

        positions = list(range(len(grouped)))

        durations = [
            item["average_duration"]
            for item in grouped
        ]

        labels = [
            self.SHORT_NAMES.get(
                item["test_id"],
                item["test_name"]
            )
            for item in grouped
        ]

        bar = pg.BarGraphItem(
            x=positions,
            height=durations,
            width=0.6,
            brush=pg.mkBrush("#38BDF8")
        )

        plot.addItem(bar)

        plot.getAxis("bottom").setTicks([
            list(zip(positions, labels))
        ])

        plot.setLabel("left", "Süre (ms)", color="#CBD5E1")

        self.label_bars(plot, positions, durations, "{:.3f}")
        plot.setLimits(yMin=0)
        plot.setYRange(0, max(max(durations) * 1.2, 0.001), padding=0)

    def draw_success_rate(self, grouped):

        plot = self.plots["success"]

        if not grouped:

            self.show_empty_plot(plot)
            return

        self.reset_plot(plot)

        positions = list(range(len(grouped)))

        rates = [
            item["success_rate"]
            for item in grouped
        ]

        labels = [
            self.SHORT_NAMES.get(
                item["test_id"],
                item["test_name"]
            )
            for item in grouped
        ]

        bar = pg.BarGraphItem(
            x=positions,
            height=rates,
            width=0.6,
            brush=pg.mkBrush("#4ADE80")
        )

        plot.addItem(bar)

        plot.getAxis("bottom").setTicks([
            list(zip(positions, labels))
        ])

        plot.setLabel("left", "Başarı Oranı (%)", color="#CBD5E1")
        self.label_bars(plot, positions, rates, "{:.1f}%")
        plot.setLimits(yMin=0)
        plot.setYRange(0, 115, padding=0)

    @staticmethod
    def label_bars(plot, positions, values, fmt):
        for x, value in zip(positions, values):
            label = pg.TextItem(fmt.format(value), color="#E2E8F0", anchor=(0.5, 1))
            label.setPos(x, value)
            plot.addItem(label, ignoreBounds=True)

    def draw_measurements(
        self,
        plot_key,
        test_id,
        unit,
        tolerance,
        color
    ):

        plot = self.plots[plot_key]

        measurements = (
            self.analyzer.calculate_measurements(
                self.results,
                test_id
            )
        )

        if not measurements:

            self.show_empty_plot(plot)
            return

        self.reset_plot(plot)

        positions = list(
            range(1, len(measurements) + 1)
        )

        expected = [
            item["expected"]
            for item in measurements
        ]

        measured = [
            item["measured"]
            for item in measurements
        ]

        upper = [
            value + tolerance
            for value in expected
        ]

        lower = [
            value - tolerance
            for value in expected
        ]

        upper_curve = pg.PlotDataItem(
            positions,
            upper,
            pen=pg.mkPen("#4ADE80", width=1)
        )

        lower_curve = pg.PlotDataItem(
            positions,
            lower,
            pen=pg.mkPen("#4ADE80", width=1)
        )

        plot.addItem(upper_curve)
        plot.addItem(lower_curve)

        tolerance_area = pg.FillBetweenItem(
            upper_curve,
            lower_curve,
            brush=pg.mkBrush(74, 222, 128, 35)
        )

        plot.addItem(tolerance_area)

        if plot.getPlotItem().legend is None:

            plot.addLegend(
                offset=(10, 10)
            )

        plot.plot(
            positions,
            expected,
            pen=pg.mkPen(
                "#94A3B8",
                width=2
            ),
            name="Beklenen"
        )

        plot.plot(
            positions,
            measured,
            pen=pg.mkPen(color, width=2),
            symbol="o",
            symbolSize=5,
            symbolBrush=color,
            name="Ölçülen"
        )

        failed_x = []
        failed_y = []

        for index, item in enumerate(measurements):

            if not item["passed"]:

                failed_x.append(
                    positions[index]
                )

                failed_y.append(
                    item["measured"]
                )

        if failed_x:

            plot.plot(
                failed_x,
                failed_y,
                pen=None,
                symbol="o",
                symbolSize=10,
                symbolBrush="#F87171",
                symbolPen="#F87171",
                name="Başarısız"
            )

        plot.setLabel("left", unit, color="#CBD5E1")
        plot.setLabel("bottom", "Ölçüm Sırası", color="#CBD5E1")

    @staticmethod
    def format_value(value, unit):

        if value is None:
            return "-"

        return f"{value:.4f} {unit}"

    def update_measurement_statistics(
        self,
        grouped
    ):

        analog = (
            self.analyzer.calculate_measurement_statistics(
                self.results,
                "ANALOG_INPUT"
            )
        )

        pwm = (
            self.analyzer.calculate_measurement_statistics(
                self.results,
                "PWM_OUTPUT"
            )
        )

        self.analog_stats_label.setText(
            "ANALOG GİRİŞ\n"
            f"Ölçüm sayısı: {analog['count']}\n"
            "Ortalama mutlak hata: "
            f"{self.format_value(analog['mean_absolute_error'], 'V')}\n"
            "Maksimum mutlak hata: "
            f"{self.format_value(analog['max_absolute_error'], 'V')}\n"
            "Standart sapma: "
            f"{self.format_value(analog['standard_deviation'], 'V')}"
        )

        self.pwm_stats_label.setText(
            "PWM ÇIKIŞI\n"
            f"Ölçüm sayısı: {pwm['count']}\n"
            "Ortalama mutlak hata: "
            f"{self.format_value(pwm['mean_absolute_error'], 'yüzde puan')}\n"
            "Maksimum mutlak hata: "
            f"{self.format_value(pwm['max_absolute_error'], 'yüzde puan')}\n"
            "Standart sapma: "
            f"{self.format_value(pwm['standard_deviation'], 'yüzde puan')}"
        )

        i2c = next(
            (
                item for item in grouped
                if item["test_id"] == "I2C"
            ),
            None
        )

        if i2c is None:

            self.i2c_stats_label.setText(
                "I2C HABERLEŞMESİ\n"
                "Henüz test sonucu bulunmuyor."
            )

        else:

            self.i2c_stats_label.setText(
                "I2C HABERLEŞMESİ\n"
                f"Toplam test: {i2c['total']}\n"
                f"Başarılı: {i2c['passed']}\n"
                f"Başarısız: {i2c['failed']}\n"
                f"Başarı oranı: %{i2c['success_rate']:.2f}"
            )

    def export_graphs(self):

        if not self.results:

            QMessageBox.warning(
                self,
                "Veri Bulunamadı",
                "Kaydedilecek grafik verisi bulunmuyor."
            )

            return

        directory = QFileDialog.getExistingDirectory(
            self,
            "Grafiklerin Kaydedileceği Klasör"
        )

        if not directory:
            return

        timestamp = datetime.now().strftime(
            "%Y%m%d_%H%M%S"
        )

        source = self.source_combo.currentData()

        filenames = {
            "distribution": "basari_dagilimi",
            "duration": "test_sureleri",
            "analog": "analog_olcumleri",
            "pwm": "pwm_olcumleri",
            "success": "test_basari_oranlari"
        }

        titles = {
            "distribution": "Test Başarı Dağılımı",
            "duration": "Ortalama Test Süreleri",
            "analog": "Analog Giriş Ölçümleri",
            "pwm": "PWM Görev Döngüsü",
            "success": "Test Türüne Göre Başarı Oranı"
        }
        saved_count = 0

        try:

            for key, plot in self.plots.items():

                filename = (
                    Path(directory)
                    / f"{source}_{filenames[key]}_{timestamp}.png"
                )

                plot_item = plot.getPlotItem()

                previous_title = plot_item.titleLabel.text

                source_title = (
                    "Simülasyon"
                    if source == "simulation"
                    else "Gerçek Donanım"
                )

                plot_item.setTitle(
                    f"{source_title} - {titles[key]} | {self.scope_combo.currentText()}",
                    color="#E2E8F0", size="12pt"
                )

                try:

                    exporter = (
                        pg.exporters.ImageExporter(
                            plot_item
                        )
                    )

                    exporter.parameters()["width"] = 1600

                    exporter.export(str(filename))

                    saved_count += 1

                finally:

                    plot_item.setTitle(previous_title)

            QMessageBox.information(
                self,
                "Grafikler Kaydedildi",
                f"{saved_count} grafik başarıyla kaydedildi."
            )

        except Exception as error:

            QMessageBox.critical(
                self,
                "Grafik Kaydetme Hatası",
                str(error)
            )

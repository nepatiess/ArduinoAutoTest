from collections import deque
from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QTableWidget, QTableWidgetItem, QHeaderView, QAbstractItemView)
import pyqtgraph as pg
from PySide6.QtGui import QColor


class LiveMonitor(QWidget):
    def __init__(self):
        super().__init__()
        self.samples = {key: deque(maxlen=200) for key in ('ANALOG_INPUT', 'PWM_OUTPUT')}
        self.counts = dict.fromkeys(self.samples, 0)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 14, 24, 14)
        title = QLabel('Canlı İzleme')
        title.setStyleSheet('font-size: 30px; font-weight: bold;')
        layout.addWidget(QLabel('Test sırasında alınan ölçümler • Son 200 örnek'))
        self.status = QLabel('Test sonucu bekleniyor.')
        layout.addWidget(self.status)
        self.curves = {}
        self.markers = {}
        for key, title, unit, color in [('ANALOG_INPUT', 'Analog giriş', 'V', '#38BDF8'), ('PWM_OUTPUT', 'PWM görev döngüsü', '%', '#4ADE80')]:
            plot = pg.PlotWidget(title=title, background='#1E293B')
            plot.setLabel('left', title, units=unit)
            plot.setLabel('bottom', 'Örnek numarası')
            plot.showGrid(x=True, y=True, alpha=0.2)
            target, tolerance = (2.5, 0.05) if key == 'ANALOG_INPUT' else (128 / 255 * 100, 2.0)
            band = pg.LinearRegionItem((target-tolerance, target+tolerance), orientation='horizontal', movable=False, brush=pg.mkBrush(34, 197, 94, 35), pen=pg.mkPen('#4ADE80'))
            band.setZValue(-10)
            plot.addItem(band)
            plot.addItem(pg.InfiniteLine(pos=target, angle=0, movable=False, pen=pg.mkPen('#4ADE80')))
            for axis in ('left', 'bottom'):
                plot.getAxis(axis).setTextPen(pg.mkPen('#CBD5E1'))
            self.markers[key] = plot.plot(pen=None, symbol='o', symbolSize=7, symbolBrush='#F87171')
            self.curves[key] = plot.plot(pen=pg.mkPen(color, width=2), symbol='o', symbolSize=4)
            layout.addWidget(plot, 1)
        self.table = QTableWidget(0, 4)
        self.table.setHorizontalHeaderLabels(['Test', 'Ölçülen', 'Durum', 'Kaynak'])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.table.verticalHeader().setVisible(False)
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        layout.addWidget(self.table, 1)
        clear = QPushButton('İzleme Ekranını Temizle')
        clear.clicked.connect(self.clear)
        layout.addWidget(clear)
        self.source = None

    def clear(self):
        for key, values in self.samples.items():
            values.clear()
            self.counts[key] = 0
            self.curves[key].setData([], [])
            self.markers[key].setData([], [])
        self.table.setRowCount(0)
        self.status.setText('Test sonucu bekleniyor.')
        self.source = None

    def add_result(self, result, *args):
        if self.source is not None and self.source != result.source:
            self.clear()
        self.source = result.source
        source = 'Gerçek donanım' if result.source == 'hardware' else 'Simülasyon'
        self.status.setText(f'Son ölçüm: {result.name} | {source}')
        self.table.insertRow(0)
        for col, value in enumerate((result.name, result.measured, 'Başarılı' if result.passed else 'Başarısız', source)):
            item = QTableWidgetItem(str(value))
            if col == 2:
                item.setForeground(QColor("#4ADE80" if result.passed else "#F87171"))
            self.table.setItem(0, col, item)
        if self.table.rowCount() > 200:
            self.table.removeRow(200)
        key = result.test_id
        if key in self.samples:
            try:
                value = float(str(result.measured).replace('V', '').replace('%', '').strip().replace(',', '.'))
            except ValueError:
                return
            self.counts[key] += 1
            self.samples[key].append((self.counts[key], value, result.passed))
            x, y, passed = zip(*self.samples[key])
            self.curves[key].setData(list(x), list(y))
            failed = [(a,b) for a,b,ok in self.samples[key] if not ok]
            self.markers[key].setData([a for a,b in failed], [b for a,b in failed])

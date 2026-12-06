
APP_STYLE = """
QMainWindow, QWidget {
    background-color: #0F172A;
    color: #E2E8F0;
    font-family: Segoe UI;
    font-size: 14px;
}

QFrame#sidebar {
    background-color: #111827;
    border-right: 1px solid #334155;
}

QFrame#header {
    background-color: #1E293B;
    border-bottom: 1px solid #334155;
}

QFrame#card {
    background-color: #1E293B;
    border: 1px solid #334155;
    border-radius: 12px;
}

QLabel, QCheckBox {
    background-color: transparent;
}

QPushButton {
    background-color: #0284C7;
    color: white;
    border: none;
    border-radius: 8px;
    padding: 12px;
    font-weight: bold;
}

QPushButton:hover {
    background-color: #0369A1;
}

QPushButton:disabled {
    background-color: #334155;
    color: #94A3B8;
}

QPushButton#navButton {
    background-color: transparent;
    color: #94A3B8;
    text-align: left;
    padding: 14px;
    font-weight: normal;
}

QPushButton#navButton:hover {
    background-color: #1E293B;
    color: white;
}

QPushButton#navButton:checked {
    background-color: #1E3A50;
    color: #38BDF8;
    font-weight: bold;
}

QTableWidget {
    background-color: #1E293B;
    alternate-background-color: #182335;
    border: 1px solid #334155;
    border-radius: 8px;
    gridline-color: #334155;
    selection-background-color: #1E3A50;
}

QHeaderView::section {
    background-color: #334155;
    color: #E2E8F0;
    padding: 12px;
    border: none;
    font-weight: bold;
}

QComboBox, QSpinBox, QLineEdit {
    background-color: #1E293B;
    color: #E2E8F0;
    border: 1px solid #475569;
    border-radius: 6px;
    padding: 8px;
    min-height: 22px;
}

QComboBox:hover, QSpinBox:hover, QLineEdit:hover {
    border: 1px solid #38BDF8;
}

QComboBox QAbstractItemView {
    background-color: #1E293B;
    color: #E2E8F0;
    selection-background-color: #0284C7;
}

QComboBox:disabled, QLineEdit:disabled,
QSpinBox:disabled {
    background-color: #334155;
    color: #94A3B8;
}

QCheckBox {
    spacing: 10px;
}

QCheckBox::indicator {
    width: 18px;
    height: 18px;
}

QProgressBar {
    background-color: #1E293B;
    border: 1px solid #334155;
    border-radius: 7px;
    text-align: center;
    min-height: 24px;
}

QProgressBar::chunk {
    background-color: #0284C7;
    border-radius: 6px;
}

QScrollBar:vertical {
    background-color: #0F172A;
    width: 10px;
}

QScrollBar::handle:vertical {
    background-color: #475569;
    border-radius: 5px;
    min-height: 25px;
}

QScrollBar::add-line:vertical,
QScrollBar::sub-line:vertical {
    height: 0px;
}
"""

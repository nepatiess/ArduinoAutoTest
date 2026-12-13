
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

# Checkbox ve SpinBox görünüm iyileştirmeleri

from pathlib import Path

ICON_DIR = (
    Path(__file__).resolve().parents[2]
    / "assets"
    / "icons"
).as_posix()

APP_STYLE += """
QCheckBox {
    color: #E2E8F0;
    spacing: 10px;
    padding: 3px;
    font-size: 13px;
}

QCheckBox::indicator {
    width: 18px;
    height: 18px;
    border: 1px solid #64748B;
    border-radius: 4px;
    background-color: #0F172A;
}

QCheckBox::indicator:unchecked:hover {
    border: 1px solid #38BDF8;
    background-color: #334155;
}

QCheckBox::indicator:checked {
    background-color: #38BDF8;
    border: 1px solid #38BDF8;
    image: url("__ICON_DIR__/check.svg");
}

QCheckBox::indicator:checked:hover {
    background-color: #7DD3FC;
    border: 1px solid #7DD3FC;
}

QCheckBox::indicator:disabled {
    background-color: #334155;
    border: 1px solid #475569;
}

QCheckBox::indicator:checked:disabled {
    background-color: #64748B;
    image: url("__ICON_DIR__/check.svg");
}

QCheckBox:disabled {
    color: #64748B;
}

/* Test tekrar sayısı */

QSpinBox {
    background-color: #0F172A;
    color: #F1F5F9;
    border: 1px solid #64748B;
    border-radius: 6px;
    padding: 5px 28px 5px 10px;
    min-width: 40px;
    min-height: 28px;
    font-size: 14px;
}

QSpinBox:hover {
    border: 1px solid #38BDF8;
}

QSpinBox:focus {
    border: 1px solid #38BDF8;
}

QSpinBox::up-button {
    subcontrol-origin: border;
    subcontrol-position: top right;
    width: 24px;
    background-color: #475569;
    border-left: 1px solid #64748B;
    border-top-right-radius: 5px;
}

QSpinBox::down-button {
    subcontrol-origin: border;
    subcontrol-position: bottom right;
    width: 24px;
    background-color: #475569;
    border-left: 1px solid #64748B;
    border-top: 1px solid #64748B;
    border-bottom-right-radius: 5px;
}

QSpinBox::up-button:hover,
QSpinBox::down-button:hover {
    background-color: #64748B;
}

QSpinBox::up-button:pressed,
QSpinBox::down-button:pressed {
    background-color: #0284C7;
}

QSpinBox::up-button:disabled,
QSpinBox::down-button:disabled,
QSpinBox::up-button:off,
QSpinBox::down-button:off {
    background-color: #334155;
}

QSpinBox::up-arrow {
    image: url("__ICON_DIR__/arrow_up.svg");
    width: 12px;
    height: 12px;
}

QSpinBox::down-arrow {
    image: url("__ICON_DIR__/arrow_down.svg");
    width: 12px;
    height: 12px;
}

QSpinBox:disabled {
    color: #64748B;
    border: 1px solid #334155;
}
""".replace("__ICON_DIR__", ICON_DIR)

APP_STYLE += """
QRadioButton { background: transparent; spacing: 9px; padding: 3px; }
QRadioButton::indicator { width: 16px; height: 16px; border: 2px solid #94A3B8; border-radius: 9px; background: #0F172A; }
QRadioButton::indicator:checked { background: #38BDF8; border: 2px solid #E0F2FE; }
QRadioButton::indicator:disabled { background: #334155; border-color: #64748B; }
QRadioButton:disabled { color: #94A3B8; }
QComboBox::drop-down { subcontrol-origin: padding; subcontrol-position: top right; width: 24px; border: none; }
QComboBox::down-arrow { image: url("__ICON_DIR__/arrow_down.svg"); width: 12px; height: 12px; }
""".replace("__ICON_DIR__", ICON_DIR)

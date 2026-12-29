STYLE = """
* { font-family: 'Segoe UI'; font-size: 13px; }
QWidget { color: #182a39; }
QWidget#dashboard, QScrollArea, QWidget#viewport { background: #ffffff; }
QScrollArea { border: none; }
QLabel { background: transparent; }
QLabel#brand { font-size: 27px; font-weight: 700; }
QLabel#subtitle { color: #475a68; font-size: 13px; }
QLabel#section { font-size: 17px; font-weight: 650; }
QLabel#cardLabel { color: #435667; font-size: 13px; font-weight: 600; }
QLabel#metric { font-size: 31px; font-weight: 700; }
QLabel#metricUnit { color: #475a68; font-size: 16px; font-weight: 600; }
QLabel#small { color: #526476; font-size: 12px; }
QFrame[sensor="true"] QLabel#cardLabel,
QFrame[sensor="true"] QLabel#metricUnit,
QFrame[sensor="true"] QLabel#small { color: #000000; }
QLabel#deviceName { font-size: 14px; font-weight: 650; }
QLabel#chartName { font-size: 14px; font-weight: 650; }
QLabel#mode {
    color: #175839; background: #edf8f0; border: 1px solid #c7e5d0;
    border-radius: 13px; font-weight: 650; padding: 5px 11px;
}
QLabel#mode[paused="true"] {
    color: #88491d; background: #fff3e4; border-color: #f0d4ac;
}
QFrame#card { background: #ffffff; border: 1px solid #d5e1e8; border-radius: 15px; }
QFrame#device { background: #f7fafc; border: 1px solid #dee8ed; border-radius: 11px; }
QFrame#device[active="true"] { background: #edf8f1; border-color: #bbdec8; }
QPushButton, QComboBox {
    color: #263e50; background: #f1f6f9; border: 1px solid #ccdce4;
    border-radius: 7px; padding: 5px 10px;
}
QPushButton:hover, QComboBox:hover { background: #e5eff5; }
QPushButton:focus, QComboBox:focus { border-color: #347ab3; }
QPushButton:disabled { color: #647685; background: #f6f8fa; border-color: #dce5ea; }
QComboBox { min-width: 65px; }
QComboBox QAbstractItemView { background: #f1f6f9; selection-background-color: #d8eaf4; }
QLabel#deviceState { color: #526476; font-size: 11px; font-weight: 700; }
QLabel#deviceState[active="true"] { color: #175839; }
QScrollBar:vertical { background: #ffffff; width: 10px; }
QScrollBar::handle:vertical { background: #c5d2da; border-radius: 4px; min-height: 25px; }
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0px; }
QToolTip { color: #172b39; background: #f1f7fa; border: 1px solid #bdced8; }
"""

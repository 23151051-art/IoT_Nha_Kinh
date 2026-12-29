import sys
from datetime import datetime, timedelta
from math import ceil, floor
from os import environ
from pathlib import Path

from PyQt5.QtCore import QPointF, QRectF, QSize, Qt, QTimer
from PyQt5.QtGui import QColor, QFont, QFontDatabase, QKeySequence, QLinearGradient, QPainter, QPainterPath, QPen
from PyQt5.QtWidgets import (
    QApplication, QComboBox, QFrame, QHBoxLayout, QLabel, QMainWindow,
    QPushButton, QScrollArea, QShortcut, QSizePolicy, QVBoxLayout, QWidget,
)

from simulation import Greenhouse
from theme import STYLE


GREEN = '#23734d'
AMBER = '#a95113'
BLUE = '#176c99'
STUDENT = None


def label(text, role):
    widget = QLabel(text)
    widget.setObjectName(role)
    return widget


def panel(role='card'):
    widget = QFrame()
    widget.setObjectName(role)
    return widget


def set_flag(widget, name, value):
    widget.setProperty(name, value)
    widget.style().unpolish(widget)
    widget.style().polish(widget)
    widget.update()


def vertical(widget, margins, spacing):
    layout = QVBoxLayout(widget)
    layout.setContentsMargins(*margins)
    layout.setSpacing(spacing)
    return layout


class Icon(QWidget):
    def __init__(self, kind, color=GREEN, size=38):
        super().__init__()
        self.kind = kind
        self.color = QColor(color)
        self.angle = 0
        self.active = False
        self.setFixedSize(size, size)

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        painter.translate(self.width() / 2 - 12, self.height() / 2 - 12)
        painter.setPen(QPen(self.color, 1.55, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
        painter.setBrush(Qt.NoBrush)
        path = QPainterPath()

        if self.kind == 'temperature':
            path.moveTo(9, 14)
            path.lineTo(9, 5)
            path.cubicTo(9, 1, 15, 1, 15, 5)
            path.lineTo(15, 14)
            path.cubicTo(20, 18, 16, 22, 12, 22)
            path.cubicTo(8, 22, 4, 18, 9, 14)
            painter.drawLine(12, 9, 12, 17)
            painter.drawEllipse(QPointF(12, 18), 1.6, 1.6)
        elif self.kind in ('humidity', 'mist'):
            path.moveTo(12, 3)
            path.cubicTo(9, 8, 5, 11, 5, 15)
            path.cubicTo(5, 24, 19, 24, 19, 15)
            path.cubicTo(19, 11, 15, 8, 12, 3)
            path.moveTo(8.5, 15)
            path.quadTo(8.5, 18, 11, 18.5)
        elif self.kind == 'fan':
            center = QPointF(12, 12)
            painter.translate(center)
            painter.rotate(self.angle)
            painter.translate(-center)
            for _ in range(3):
                blade = QPainterPath(QPointF(13, 10))
                blade.cubicTo(13, 4, 16, 2, 19, 5)
                blade.cubicTo(22, 8, 19, 11, 15, 11)
                painter.drawPath(blade)
                painter.translate(center)
                painter.rotate(120)
                painter.translate(-center)
            painter.drawEllipse(center, 2.3, 2.3)
        elif self.kind == 'pump':
            painter.drawRoundedRect(QRectF(4, 11, 13, 8), 2, 2)
            painter.drawEllipse(QPointF(10.5, 15), 1.6, 1.6)
            path.moveTo(17, 14)
            path.lineTo(21, 14)
            path.lineTo(21, 7)
            path.lineTo(15, 7)
            path.moveTo(5, 21)
            path.lineTo(17, 21)
            path.moveTo(4, 14)
            path.lineTo(2, 14)
            if self.active:
                drop = QPainterPath(QPointF(16, 8))
                drop.cubicTo(13, 4, 18, 2, 19, -2)
                drop.cubicTo(20, 2, 24, 5, 21, 8)
                painter.fillPath(drop, QColor('#238fd0'))
        elif self.kind == 'light':
            path.moveTo(9, 17)
            path.cubicTo(9, 14, 6, 14, 6, 10)
            path.cubicTo(6, 2, 18, 2, 18, 10)
            path.cubicTo(18, 14, 15, 14, 15, 17)
            path.closeSubpath()
            if self.active:
                painter.fillPath(path, QColor('#ffd368'))
            painter.drawLine(10, 20, 14, 20)
            painter.drawLine(12, 1, 12, 2)
            painter.drawLine(2, 9, 3, 9)
            painter.drawLine(21, 9, 22, 9)
        elif self.kind == 'power':
            painter.drawLine(12, 2, 12, 12)
            painter.drawArc(QRectF(4, 4, 16, 17), 126 * 16, 288 * 16)
        painter.drawPath(path)


class FanIndicator(Icon):
    def __init__(self):
        super().__init__('fan', '#000000', 48)
        self.animation = QTimer(self, interval=40)
        self.animation.timeout.connect(self.advance)
        self.set_running(False)

    def advance(self):
        self.angle = (self.angle + 15) % 360
        self.update()

    def set_running(self, running):
        caption = 'Quạt đang chạy' if running else 'Quạt đã tắt'
        self.setToolTip(caption)
        self.setAccessibleName(caption)
        if running:
            self.animation.start()
        else:
            self.animation.stop()
            self.angle = 0
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        painter.setPen(Qt.NoPen)
        running = self.animation.isActive()
        painter.setBrush(QColor('#daf6f4' if running else '#edf3f9'))
        painter.drawEllipse(QRectF(3, 3, 42, 42))
        painter.translate(24, 24)
        painter.rotate(self.angle)
        colors = ('#2faaa3', '#55c8c1', '#208d9c') if running else ('#719ab1', '#9ab7c9', '#638ba5')
        for color in colors:
            blade = QPainterPath(QPointF(1, -2))
            blade.cubicTo(-5, -16, 1, -20, 9, -15)
            blade.cubicTo(15, -10, 8, -4, 3, 1)
            painter.fillPath(blade, QColor(color))
            painter.rotate(120)
        painter.setBrush(QColor('#285675'))
        painter.drawEllipse(QPointF(0, 0), 4.3, 4.3)


class DeviceIndicator(Icon):
    def __init__(self, kind, name):
        super().__init__(kind, '#000000', 48)
        self.name = name
        self.set_active(False)

    def set_active(self, enabled):
        self.active = enabled
        caption = f'{self.name} đang bật' if enabled else f'{self.name} đang tắt'
        self.setToolTip(caption)
        self.setAccessibleName(caption)
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        if self.kind == 'light':
            self.draw_bulb(painter)
        else:
            self.draw_pump(painter)

    def draw_bulb(self, painter):
        painter.setPen(Qt.NoPen)
        if self.active:
            painter.setBrush(QColor('#fff1b5'))
            painter.drawEllipse(QRectF(5, 3, 38, 38))
            painter.setPen(QPen(QColor('#e29e27'), 2, Qt.SolidLine, Qt.RoundCap))
            for start, end in [((24, 2), (24, 5)), ((7, 8), (10, 11)), ((38, 11), (41, 8)),
                               ((3, 21), (7, 21)), ((41, 21), (45, 21))]:
                painter.drawLine(QPointF(*start), QPointF(*end))
        glass = QPainterPath(QPointF(18, 35))
        glass.cubicTo(18, 29, 11, 28, 11, 20)
        glass.cubicTo(11, 5, 37, 5, 37, 20)
        glass.cubicTo(37, 28, 30, 29, 30, 35)
        glass.closeSubpath()
        painter.fillPath(glass, QColor('#ffd25f' if self.active else '#c9dbe9'))
        painter.setPen(Qt.NoPen)
        painter.setBrush(QColor('#ffffff'))
        painter.drawEllipse(QRectF(16, 14, 5, 8))
        painter.setBrush(QColor('#62798c'))
        painter.drawRoundedRect(QRectF(18, 34, 12, 8), 3, 3)
        painter.setPen(QPen(QColor('#edf4f9'), 1.2, Qt.SolidLine, Qt.RoundCap))
        painter.drawLine(20, 37, 28, 37)

    def draw_pump(self, painter):
        painter.setPen(QPen(QColor('#42618a'), 5, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
        pipe = QPainterPath(QPointF(28, 25))
        pipe.lineTo(34, 25)
        pipe.lineTo(34, 14)
        pipe.lineTo(42, 14)
        painter.drawPath(pipe)
        painter.setPen(Qt.NoPen)
        painter.setBrush(QColor('#769dc4'))
        painter.drawRoundedRect(QRectF(4, 19, 27, 19), 6, 6)
        painter.setBrush(QColor('#c8e3f6'))
        painter.drawEllipse(QRectF(10, 22, 13, 13))
        painter.setBrush(QColor('#42618a'))
        painter.drawEllipse(QRectF(14, 26, 5, 5))
        painter.drawRoundedRect(QRectF(5, 37, 26, 4), 2, 2)
        if self.active:
            water = QPainterPath(QPointF(42, 19))
            water.cubicTo(40, 24, 35, 28, 37, 32)
            water.cubicTo(40, 38, 48, 34, 47, 29)
            water.cubicTo(46, 25, 43, 22, 42, 19)
            painter.fillPath(water, QColor('#36b8eb'))
            painter.setBrush(QColor('#c1efff'))
            painter.drawEllipse(QRectF(39, 27, 3, 4))


class TemperatureFace(QWidget):
    def __init__(self):
        super().__init__()
        self.setFixedSize(59, 59)
        self.hot = False

    def update_temperature(self, temperature):
        self.hot = temperature >= 29.0
        mood = 'Nóng, đang đổ mồ hôi' if self.hot else 'Mát, dễ chịu'
        self.setAccessibleName(mood)
        self.setToolTip(f'{mood} · {temperature:.1f} °C')
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        painter.setPen(Qt.NoPen)
        painter.setBrush(QColor('#ffae76' if self.hot else '#ffda78'))
        painter.drawEllipse(QRectF(4, 5, 49, 49))
        painter.setBrush(QColor('#523921'))
        for x in (20, 37):
            painter.drawEllipse(QPointF(x, 26), 2.4, 3.0)
        painter.setPen(QPen(QColor('#523921'), 2.3, Qt.SolidLine, Qt.RoundCap))
        painter.setBrush(Qt.NoBrush)
        mouth = QPainterPath(QPointF(20, 36))
        mouth.quadTo(28.5, 28 if self.hot else 46, 37, 36)
        painter.drawPath(mouth)
        if self.hot:
            painter.drawLine(16, 20, 22, 17)
            painter.drawLine(35, 17, 41, 20)
            drop = QPainterPath(QPointF(49, 10))
            drop.cubicTo(47, 16, 42, 20, 44, 24)
            drop.cubicTo(47, 31, 57, 27, 55, 21)
            drop.cubicTo(54, 17, 51, 13, 49, 10)
            painter.fillPath(drop, QColor('#299cd4'))


class WateringLeaf(QWidget):
    def __init__(self):
        super().__init__()
        self.setFixedSize(55, 59)
        self.set_watering(False)

    def set_watering(self, enabled):
        self.watering = enabled
        caption = 'Lá cây đang được tưới' if enabled else 'Lá cây chưa được tưới'
        self.setAccessibleName(caption)
        self.setToolTip(caption)
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        leaf = QPainterPath(QPointF(9, 41))
        leaf.cubicTo(1, 21, 24, 12, 47, 12)
        leaf.cubicTo(47, 36, 30, 53, 9, 41)
        painter.fillPath(leaf, QColor('#7ac878'))
        painter.setPen(QPen(QColor('#286c42'), 2.2, Qt.SolidLine, Qt.RoundCap))
        painter.drawLine(6, 47, 36, 23)
        if self.watering:
            drop = QPainterPath(QPointF(39, 14))
            drop.cubicTo(36, 23, 30, 25, 31, 31)
            drop.cubicTo(32, 40, 47, 39, 48, 31)
            drop.cubicTo(49, 25, 42, 21, 39, 14)
            painter.fillPath(drop, QColor('#238fd0'))
            painter.setPen(Qt.NoPen)
            painter.setBrush(QColor('#b7eaff'))
            painter.drawEllipse(QRectF(34, 28, 4, 6))


class Switch(QPushButton):
    def __init__(self, title):
        super().__init__()
        self.setCheckable(True)
        self.setFixedSize(55, 30)
        self.setCursor(Qt.PointingHandCursor)
        self.setAccessibleName(title)
        self.setToolTip('Nhấn để bật hoặc tắt thiết bị')

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        active = self.isChecked()
        track = QColor('#27885b' if active else '#a2adb5')
        if self.underMouse():
            track = track.lighter(115)
        painter.setPen(QPen(QColor('#2255a0'), 1.5) if self.hasFocus() else Qt.NoPen)
        painter.setBrush(track)
        painter.drawRoundedRect(QRectF(1.5, 2.5, 52, 25), 12.5, 12.5)
        painter.setPen(Qt.NoPen)
        painter.setBrush(QColor('#ffffff'))
        painter.drawEllipse(QPointF(41 if active else 14, 15), 8.5, 8.5)


class Readout(QFrame):
    def __init__(self, name, kind, unit, note, color):
        super().__init__()
        self.setObjectName('card')
        self.setMinimumHeight(108)
        if kind in ('temperature', 'humidity'):
            self.setProperty('sensor', True)
        outer = QHBoxLayout(self)
        outer.setContentsMargins(15, 12, 15, 12)
        outer.setSpacing(12)
        outer.addWidget(Icon(kind, color, 42), 0, Qt.AlignTop)
        content = QVBoxLayout()
        content.setSpacing(0)
        content.addWidget(label(name, 'cardLabel'))
        value_row = QHBoxLayout()
        value_row.setSpacing(5)
        self.value = label('—', 'metric')
        self.value.setStyleSheet(f'color: {color};')
        value_row.addWidget(self.value, 0, Qt.AlignBaseline)
        value_row.addWidget(label(unit, 'metricUnit'), 0, Qt.AlignBaseline)
        value_row.addStretch()
        content.addLayout(value_row)
        content.addWidget(label(note, 'small'))
        outer.addLayout(content, 1)


class TimeChart(QWidget):
    def __init__(self, key, unit, color, tick_step):
        super().__init__()
        self.key = key
        self.unit = unit
        self.color = QColor(color)
        self.tick_step = tick_step
        self.setMinimumHeight(142)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.setMouseTracking(True)
        self.series = []
        self.hover_x = None
        self.end = datetime.now()
        self.window_seconds = 60

    def refresh(self, samples, seconds):
        self.end = samples[-1].time
        self.window_seconds = seconds
        start = self.end - timedelta(seconds=seconds)
        self.series = [(sample.time, getattr(sample, self.key)) for sample in samples if sample.time >= start]
        self.update()

    def sizeHint(self):
        return QSize(580, 180)

    def mouseMoveEvent(self, event):
        self.hover_x = event.x()
        self.update()

    def leaveEvent(self, event):
        self.hover_x = None
        self.update()

    def paintEvent(self, event):
        if not self.series:
            return
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        painter.setFont(QFont('Segoe UI', 8))
        plot = QRectF(38, 11, self.width() - 61, self.height() - 36)
        steps = self.tick_step
        values = [value for _, value in self.series]
        low = floor((min(values) - steps * 0.25) / steps) * steps
        high = ceil((max(values) + steps * 0.25) / steps) * steps
        while (high - low) / steps > 5:
            steps *= 2
            low = floor(low / steps) * steps
            high = ceil(high / steps) * steps

        for value in range(low, high + steps, steps):
            y = plot.bottom() - plot.height() * (value - low) / (high - low)
            painter.setPen(QPen(QColor('#c7d4dd'), 1, Qt.DotLine))
            painter.drawLine(QPointF(plot.left(), y), QPointF(plot.right(), y))
            painter.setPen(QColor('#475a68'))
            painter.drawText(QRectF(0, y - 9, 32, 18), Qt.AlignRight | Qt.AlignVCenter, str(value))

        start = self.end - timedelta(seconds=self.window_seconds)
        for i in range(5):
            ratio = i / 4
            x = plot.left() + plot.width() * ratio
            painter.setPen(QPen(QColor('#c7d4dd'), 1, Qt.DotLine))
            painter.drawLine(QPointF(x, plot.top()), QPointF(x, plot.bottom()))
            painter.setPen(QColor('#475a68'))
            stamp = start + timedelta(seconds=self.window_seconds * ratio)
            painter.drawText(QRectF(x - 31, plot.bottom() + 4, 62, 16), Qt.AlignHCenter, stamp.strftime('%H:%M:%S'))

        points = [
            QPointF(
                plot.left() + (timestamp - start).total_seconds() / self.window_seconds * plot.width(),
                plot.bottom() - (value - low) / (high - low) * plot.height(),
            )
            for timestamp, value in self.series
        ]
        line = QPainterPath(points[0])
        for point in points[1:]:
            line.lineTo(point)
        area = QPainterPath(line)
        area.lineTo(points[-1].x(), plot.bottom())
        area.lineTo(points[0].x(), plot.bottom())
        area.closeSubpath()
        gradient = QLinearGradient(0, plot.top(), 0, plot.bottom())
        tint = QColor(self.color)
        tint.setAlpha(75)
        gradient.setColorAt(0, tint)
        tint.setAlpha(6)
        gradient.setColorAt(1, tint)
        painter.fillPath(area, gradient)
        painter.setPen(QPen(self.color, 2.35, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
        painter.drawPath(line)
        painter.setBrush(self.color)
        painter.setPen(Qt.NoPen)
        painter.drawEllipse(points[-1], 3.6, 3.6)

        if self.hover_x is not None and points[0].x() <= self.hover_x <= plot.right():
            index = min(range(len(points)), key=lambda i: abs(points[i].x() - self.hover_x))
            point = points[index]
            painter.setPen(QPen(self.color, 1, Qt.DashLine))
            painter.drawLine(QPointF(point.x(), plot.top()), QPointF(point.x(), plot.bottom()))
            painter.drawEllipse(point, 4.8, 4.8)
            stamp, value = self.series[index]
            detail = f'{stamp:%H:%M:%S}   {value:.1f} {self.unit}'
            box_width = painter.fontMetrics().horizontalAdvance(detail) + 18
            x = min(point.x() + 9, plot.right() - box_width)
            box = QRectF(x, plot.top() + 2, box_width, 23)
            painter.setPen(Qt.NoPen)
            painter.setBrush(QColor('#294338'))
            painter.drawRoundedRect(box, 5, 5)
            painter.setPen(QColor('#f3fff8'))
            painter.drawText(box, Qt.AlignCenter, detail)


DEVICE_INFO = (
    ('fan', 'Quạt thông gió', 'Làm mát nhà kính', '#000000'),
    ('mist', 'Máy tạo ẩm', 'Tăng độ ẩm không khí', '#000000'),
    ('pump', 'Bơm tưới cây', 'Cấp nước cho cây', '#000000'),
    ('light', 'Đèn trồng cây', 'Bổ sung ánh sáng', '#000000'),
)


class DeviceCard(QFrame):
    def __init__(self, key, title, description, color):
        super().__init__()
        self.setObjectName('device')
        self.setMinimumHeight(74)
        outer = QHBoxLayout(self)
        outer.setContentsMargins(10, 8, 10, 8)
        outer.setSpacing(9)
        outer.addWidget(Icon(key, color, 36))
        text = QVBoxLayout()
        text.setSpacing(2)
        text.addWidget(label(title, 'deviceName'))
        text.addWidget(label(description, 'small'))
        outer.addLayout(text, 1)
        control = QVBoxLayout()
        control.setSpacing(2)
        self.switch = Switch(title)
        self.state = label('OFF', 'deviceState')
        self.state.setAlignment(Qt.AlignCenter)
        control.addWidget(self.switch)
        control.addWidget(self.state)
        outer.addLayout(control)
        self.update_state(False)

    def update_state(self, enabled):
        self.state.setText('ON' if enabled else 'OFF')
        set_flag(self.state, 'active', enabled)
        set_flag(self, 'active', enabled)


def add_chart(layout, chart, name, color):
    title = label(f'●  {name}', 'chartName')
    title.setStyleSheet(f'color: {color};')
    layout.addWidget(title)
    layout.addWidget(chart, 1)


class Dashboard(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle('Nhà kính IoT | Mô phỏng PyQt5')
        self.resize(1160, 760)
        self.setMinimumSize(680, 460)
        self.model = Greenhouse()
        self.timer = QTimer(self, interval=1000, timerType=Qt.PreciseTimer)
        self.timer.timeout.connect(self.record_sample)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        dashboard = QWidget()
        dashboard.setObjectName('dashboard')
        dashboard.setMinimumWidth(850)
        scroll.setWidget(dashboard)
        self.setCentralWidget(scroll)
        outer = vertical(dashboard, (24, 19, 24, 15), 15)
        outer.addLayout(self.build_header())
        outer.addLayout(self.build_readouts())
        body = QHBoxLayout()
        body.setSpacing(14)
        body.addWidget(self.build_charts(), 7)
        body.addWidget(self.build_devices(), 3)
        outer.addLayout(body, 1)

        footer = QHBoxLayout()
        footer.addWidget(label('DHT22 mô phỏng  /  Lấy mẫu mỗi giây', 'small'))
        footer.addStretch()
        self.last_sample = label('', 'small')
        footer.addWidget(self.last_sample)
        outer.addLayout(footer)
        self.refresh_charts()
        self.all_off.setEnabled(False)
        self.timer.start()

    def build_header(self):
        row = QHBoxLayout()
        row.setSpacing(12)
        self.face = TemperatureFace()
        row.addWidget(self.face)
        self.leaf = WateringLeaf()
        row.addWidget(self.leaf)
        self.fan_indicator = FanIndicator()
        row.addWidget(self.fan_indicator)
        self.pump_indicator = DeviceIndicator('pump', 'Bơm tưới cây')
        self.light_indicator = DeviceIndicator('light', 'Đèn trồng cây')
        row.addWidget(self.pump_indicator)
        row.addWidget(self.light_indicator)
        title = QVBoxLayout()
        title.setSpacing(0)
        title.addWidget(label('Nhà kính IoT', 'brand'))
        title.addWidget(label('Giám sát môi trường và điều khiển thiết bị', 'subtitle'))
        row.addLayout(title)
        row.addStretch()
        self.mode = label('●  Mô phỏng', 'mode')
        row.addWidget(self.mode, 0, Qt.AlignVCenter)
        self.pause_button = QPushButton('Tạm dừng')
        self.pause_button.setAccessibleName('Tạm dừng hoặc tiếp tục lấy mẫu')
        self.pause_button.setCursor(Qt.PointingHandCursor)
        self.pause_button.clicked.connect(self.toggle_sampling)
        shortcut = QShortcut(QKeySequence('Ctrl+Space'), self)
        shortcut.activated.connect(self.toggle_sampling)
        row.addWidget(self.pause_button, 0, Qt.AlignVCenter)
        return row

    def build_readouts(self):
        layout = QHBoxLayout()
        layout.setSpacing(14)
        self.temp = Readout('Nhiệt độ', 'temperature', '°C', 'Nhiệt độ không khí', '#000000')
        self.humidity = Readout('Độ ẩm', 'humidity', '%', 'Độ ẩm tương đối', '#000000')
        for readout in (self.temp, self.humidity):
            layout.addWidget(readout, 1)
        layout.addWidget(self.build_student_card(), 2)
        return layout

    def build_student_card(self):
        card = panel()
        row = QHBoxLayout(card)
        row.setContentsMargins(12, 8, 12, 8)
        row.setSpacing(10)
        details = QVBoxLayout()
        details.setSpacing(2)
        school = label('ĐH Sư phạm Kỹ thuật TP.HCM', 'cardLabel')
        details.addWidget(school)
        if STUDENT:
            name, student_id = STUDENT
            details.addWidget(label(name, 'deviceName'))
            details.addWidget(label(f'MSSV {student_id}', 'small'))
        row.addLayout(details, 1)
        return card

    def build_charts(self):
        card = panel()
        box = vertical(card, (15, 12, 15, 10), 5)
        header = QHBoxLayout()
        header.addWidget(label('Diễn biến theo thời gian', 'section'))
        header.addStretch()
        self.span = QComboBox()
        self.span.setAccessibleName('Khoảng thời gian biểu đồ')
        for text, seconds in (('30 giây', 30), ('1 phút', 60), ('3 phút', 180)):
            self.span.addItem(text, seconds)
        self.span.setCurrentIndex(1)
        self.span.currentIndexChanged.connect(self.refresh_charts)
        header.addWidget(self.span)
        box.addLayout(header)
        self.temp_chart = TimeChart('temperature', '°C', AMBER, 1)
        self.humidity_chart = TimeChart('humidity', '%', BLUE, 2)
        add_chart(box, self.temp_chart, 'Nhiệt độ (°C)', '#000000')
        add_chart(box, self.humidity_chart, 'Độ ẩm tương đối (%)', '#000000')
        return card

    def build_devices(self):
        card = panel()
        card.setMinimumWidth(285)
        box = vertical(card, (13, 12, 13, 12), 9)
        box.addWidget(label('Điều khiển thiết bị', 'section'))
        self.devices = {}
        for key, title, description, color in DEVICE_INFO:
            device = DeviceCard(key, title, description, color)
            device.switch.toggled.connect(lambda enabled, key=key: self.switch_device(key, enabled))
            self.devices[key] = device
            box.addWidget(device)
        box.addStretch()
        self.all_off = QPushButton('Tắt tất cả')
        self.all_off.setCursor(Qt.PointingHandCursor)
        self.all_off.clicked.connect(self.turn_off)
        box.addWidget(self.all_off)
        return card

    def switch_device(self, key, enabled):
        self.model.devices[key] = enabled
        self.devices[key].update_state(enabled)
        if key == 'pump':
            self.leaf.set_watering(enabled)
            self.pump_indicator.set_active(enabled)
        elif key == 'fan':
            self.fan_indicator.set_running(enabled)
        elif key == 'light':
            self.light_indicator.set_active(enabled)
        self.all_off.setEnabled(any(self.model.devices.values()))

    def turn_off(self):
        for device in self.devices.values():
            device.switch.setChecked(False)

    def record_sample(self):
        self.model.record(datetime.now())
        self.refresh_charts()

    def refresh_charts(self):
        samples = self.model.samples
        latest = samples[-1]
        self.face.update_temperature(latest.temperature)
        self.temp.value.setText(f'{latest.temperature:.1f}')
        self.humidity.value.setText(f'{latest.humidity:.1f}')
        self.last_sample.setText(f'Mẫu gần nhất  {latest.time:%H:%M:%S}')
        seconds = self.span.currentData()
        self.temp_chart.refresh(samples, seconds)
        self.humidity_chart.refresh(samples, seconds)

    def toggle_sampling(self):
        if self.timer.isActive():
            self.timer.stop()
            self.mode.setText('●  Đang tạm dừng')
            self.pause_button.setText('Tiếp tục')
            set_flag(self.mode, 'paused', True)
        else:
            self.timer.start()
            self.record_sample()
            self.mode.setText('●  Mô phỏng')
            self.pause_button.setText('Tạm dừng')
            set_flag(self.mode, 'paused', False)


def make_application():
    QApplication.setAttribute(Qt.AA_EnableHighDpiScaling)
    QApplication.setAttribute(Qt.AA_UseHighDpiPixmaps)
    app = QApplication(sys.argv)
    app.setStyle('Fusion')
    if sys.platform == 'win32' and 'Segoe UI' not in QFontDatabase().families():
        fonts_directory = Path(environ.get('WINDIR', r'C:\Windows')) / 'Fonts'
        for filename in ('segoeui.ttf', 'seguisb.ttf', 'segoeuib.ttf'):
            QFontDatabase.addApplicationFont(str(fonts_directory / filename))
    app.setStyleSheet(STYLE)
    return app


def main():
    app = make_application()
    dashboard = Dashboard()
    dashboard.show()
    return app.exec_()


if __name__ == '__main__':
    sys.exit(main())

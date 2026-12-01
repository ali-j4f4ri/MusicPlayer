"""Small custom widgets: panels with title bars, the mascot scene,
an LED-style spectrum display and an eliding LCD label."""
import math
import random
from pathlib import Path

from PySide6.QtCore import QPointF, QRectF, Qt, QTimer
from PySide6.QtGui import (
    QBrush, QColor, QFontMetrics, QLinearGradient, QPainter, QPen, QPixmap,
)
from PySide6.QtWidgets import QFrame, QLabel, QSizePolicy, QVBoxLayout, QWidget


class Panel(QFrame):
    """A bevelled window-like box with a gradient title bar."""

    def __init__(self, title="", parent=None):
        super().__init__(parent)
        self.setObjectName("panel")
        outer = QVBoxLayout(self)
        outer.setContentsMargins(3, 3, 3, 3)
        outer.setSpacing(0)

        self.title_label = QLabel(title)
        self.title_label.setObjectName("titleBar")
        outer.addWidget(self.title_label)

        self.body = QWidget()
        self.body.setObjectName("panelBody")
        self.body_layout = QVBoxLayout(self.body)
        self.body_layout.setContentsMargins(10, 10, 10, 10)
        self.body_layout.setSpacing(8)
        outer.addWidget(self.body, 1)

    def set_title(self, text):
        self.title_label.setText(text)


class ElidedLabel(QLabel):
    """Single-line label that shows … instead of growing the window."""

    def __init__(self, text="", parent=None):
        super().__init__(parent)
        self._full = text
        self.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Preferred)
        self.setMinimumWidth(10)
        self._apply()

    def setText(self, text):  # noqa: N802 (Qt naming)
        self._full = text
        self._apply()

    def resizeEvent(self, event):  # noqa: N802
        super().resizeEvent(event)
        self._apply()

    def _apply(self):
        fm = QFontMetrics(self.font())
        elided = fm.elidedText(self._full, Qt.TextElideMode.ElideRight, max(10, self.width()))
        super().setText(elided)
        self.setToolTip(self._full if elided != self._full else "")


class MascotView(QWidget):
    """Sunset city-pop scene with the headphone girl standing in front."""

    def __init__(self, image_path: Path, parent=None):
        super().__init__(parent)
        self._source = QPixmap(str(image_path))
        self._scaled = None
        self._scaled_for = None
        self.setMinimumSize(200, 230)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        rng = random.Random(7)
        self._stars = [(rng.random(), rng.random() * 0.45, rng.choice((1, 1, 2))) for _ in range(26)]
        self._skyline = []
        x = 0.0
        while x < 1.0:
            w = rng.uniform(0.05, 0.11)
            self._skyline.append((x, w, rng.uniform(0.08, 0.26)))
            x += w

    def paintEvent(self, _event):  # noqa: N802
        p = QPainter(self)
        w, h = self.width(), self.height()

        # sky
        sky = QLinearGradient(0, 0, 0, h)
        sky.setColorAt(0.00, QColor("#1B1250"))
        sky.setColorAt(0.45, QColor("#7A2FA8"))
        sky.setColorAt(0.75, QColor("#FF5FA2"))
        sky.setColorAt(1.00, QColor("#FFB36B"))
        p.fillRect(0, 0, w, h, QBrush(sky))

        # stars (plain pixels, no antialiasing = more 90s)
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QColor(255, 255, 255, 200))
        for sx, sy, s in self._stars:
            p.drawRect(int(sx * w), int(sy * h), s, s)

        # striped retro sun
        r = min(w, h) * 0.30
        cx, cy = w * 0.5, h * 0.58
        sun = QLinearGradient(0, cy - r, 0, cy + r)
        sun.setColorAt(0, QColor("#FFE36B"))
        sun.setColorAt(1, QColor("#FF4F9A"))
        p.setBrush(QBrush(sun))
        p.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        p.drawEllipse(QPointF(cx, cy), r, r)
        p.setRenderHint(QPainter.RenderHint.Antialiasing, False)
        # horizontal slits across the lower half of the sun
        p.setBrush(QColor("#A53F9E"))
        gap = r * 0.12
        y = cy + r * 0.05
        for i in range(5):
            p.drawRect(QRectF(cx - r, y, 2 * r, gap * (0.35 + i * 0.18)))
            y += gap * 1.45

        # skyline
        p.setBrush(QColor("#241446"))
        base = h
        for sx, sw, sh in self._skyline:
            p.drawRect(QRectF(sx * w, base - sh * h, sw * w + 1, sh * h))
        p.setBrush(QColor(255, 226, 120, 190))
        for sx, sw, sh in self._skyline:  # little lit windows
            for wy in range(int(base - sh * h + 6), int(base - 4), 9):
                p.drawRect(int(sx * w + 4), wy, 2, 3)
                if sw * w > 26:
                    p.drawRect(int(sx * w + sw * w - 7), wy + 3, 2, 3)

        # girl
        if not self._source.isNull():
            target_h = int(h * 0.92)
            key = (w, h)
            if self._scaled_for != key:
                self._scaled = self._source.scaled(
                    int(w * 0.94), target_h,
                    Qt.AspectRatioMode.KeepAspectRatio,
                    Qt.TransformationMode.SmoothTransformation,
                )
                self._scaled_for = key
            pm = self._scaled
            p.drawPixmap((w - pm.width()) // 2, h - pm.height(), pm)
        p.end()


class Visualizer(QWidget):
    """Fake spectrum bars, drawn as LED segments. Pure eye candy."""

    BARS = 24
    SEGMENTS = 9

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumHeight(54)
        self._levels = [0.0] * self.BARS
        self._targets = [0.0] * self.BARS
        self._phase = 0.0
        self._active = False
        self._timer = QTimer(self)
        self._timer.setInterval(70)
        self._timer.timeout.connect(self._tick)
        self._timer.start()

    def set_active(self, active: bool):
        self._active = active

    def _tick(self):
        self._phase += 0.35
        for i in range(self.BARS):
            if self._active:
                base = 0.55 + 0.35 * math.sin(self._phase + i * 0.55)
                self._targets[i] = max(0.05, min(1.0, base * random.uniform(0.55, 1.0)))
            else:
                self._targets[i] = 0.0
            # rise fast, fall slowly
            cur = self._levels[i]
            tgt = self._targets[i]
            self._levels[i] = cur + (tgt - cur) * (0.6 if tgt > cur else 0.25)
        self.update()

    def paintEvent(self, _event):  # noqa: N802
        p = QPainter(self)
        p.fillRect(self.rect(), QColor("#0B1A24"))
        w, h = self.width(), self.height()
        pad = 6
        bw = (w - pad * 2) / self.BARS
        sh = (h - pad * 2) / self.SEGMENTS
        p.setPen(Qt.PenStyle.NoPen)
        for i, level in enumerate(self._levels):
            lit = int(round(level * self.SEGMENTS))
            for s in range(self.SEGMENTS):
                on = s < lit
                if s >= self.SEGMENTS - 2:
                    color = QColor("#FF6FB5") if on else QColor("#2A1830")
                elif s >= self.SEGMENTS - 5:
                    color = QColor("#B58CFF") if on else QColor("#1D2040")
                else:
                    color = QColor("#38D6E8") if on else QColor("#10333B")
                x = pad + i * bw
                y = h - pad - (s + 1) * sh
                p.fillRect(QRectF(x + 1, y + 1, bw - 2, sh - 2), color)
        p.end()

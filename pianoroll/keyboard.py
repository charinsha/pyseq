from PyQt6.QtCore import Qt, QRectF
from PyQt6.QtWidgets import QWidget
from PyQt6.QtGui import QPainter, QColor, QPen, QFont
from constants import NOTE_HEIGHT, NOTE_MAX, NOTE_MIN, KEYBOARD_WIDTH
from note_logic import is_black_key, note_name


class KeyboardWidget(QWidget):
    def __init__(self, pianoroll):
        super().__init__()
        self.pianoroll = pianoroll
        self.setFixedWidth(KEYBOARD_WIDTH)
        self.scroll_y = 0

    def set_scroll_y(self, value):
        self.scroll_y = value
        self.update()

    def paintEvent(self, event):
        p = QPainter(self)
        p.fillRect(self.rect(), QColor(40, 40, 40))

        h = self.height()

        # Рисуем клавиши, смещая их на scroll_y
        for pitch in range(NOTE_MIN, NOTE_MAX + 1):
            y = (NOTE_MAX - pitch) * NOTE_HEIGHT - self.scroll_y

            if y < -NOTE_HEIGHT or y > h:
                continue

            rect = QRectF(0, y, KEYBOARD_WIDTH, NOTE_HEIGHT)

            if is_black_key(pitch):
                p.fillRect(rect, QColor(20, 20, 20))
                p.setPen(QColor(100, 100, 100))
                p.drawRect(rect)
            else:
                p.fillRect(rect, QColor(240, 240, 240))
                p.setPen(QColor(150, 150, 150))
                p.drawRect(rect)

                # подписи только на C
                if pitch % 12 == 0:
                    p.setPen(QColor(0, 0, 0))
                    p.setFont(QFont("Segoe UI", 8))
                    p.drawText(4, int(y) + 12, note_name(pitch))

        # разделительная линия
        p.setPen(QPen(QColor(0, 0, 0), 2))
        p.drawLine(KEYBOARD_WIDTH, 0, KEYBOARD_WIDTH, h)

    def mousePressEvent(self, event):
        pos = event.position()
        if event.button() == Qt.MouseButton.LeftButton:
            pitch = NOTE_MAX - int((pos.y() + self.scroll_y) / NOTE_HEIGHT)
            if NOTE_MIN <= pitch <= NOTE_MAX:
                self.pianoroll.generator.play_note(pitch, 1)

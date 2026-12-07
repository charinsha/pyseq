from PyQt6.QtWidgets import QGraphicsView, QGraphicsScene, QGraphicsRectItem, QGraphicsLineItem, QGraphicsTextItem, QGraphicsPolygonItem, QGraphicsPathItem
from PyQt6.QtCore import Qt, QPointF, QRectF, QTimer
from PyQt6.QtGui import QPainter, QColor, QPen, QBrush, QFont, QPolygonF, QPainterPath

from constants import (
    MAX_BARS,
    NOTE_HEIGHT,
    NOTE_MIN,
    NOTE_MAX,
    SNAP_PIANOROLL_DIV,
)

from model import note
from note_logic import is_black_key, note_name

class NoteItem(QGraphicsRectItem):
    def __init__(self, note):
        super().__init__(0, 0, note.duration * 100, NOTE_HEIGHT)   # локальный rect
        self.note = note
        note.item = self

        self.setFlag(QGraphicsRectItem.GraphicsItemFlag.ItemIsSelectable, True)
        self.setFlag(QGraphicsRectItem.GraphicsItemFlag.ItemIsMovable, True)
        self.setFlag(QGraphicsRectItem.GraphicsItemFlag.ItemSendsGeometryChanges, True)

        self.setPos(note.start * 100, (NOTE_MAX - note.pitch) * NOTE_HEIGHT)   # позиция в сцене
        self.setBrush(QBrush(QColor(0, 255, 0)))

    def itemChange(self, change, value):
        if change == QGraphicsRectItem.GraphicsItemChange.ItemPositionChange:
            step_x = 100.0 / SNAP_PIANOROLL_DIV
            return QPointF(
                round(value.x() / step_x) * step_x,
                round(value.y() / NOTE_HEIGHT) * NOTE_HEIGHT,
            )
        elif change == QGraphicsRectItem.GraphicsItemChange.ItemPositionHasChanged:
            self.note.start = self.pos().x() / 100
            self.note.pitch = NOTE_MAX - int(self.pos().y() / NOTE_HEIGHT)
            self.note.bounds = self.sceneBoundingRect()
        return super().itemChange(change, value)

class SceneBuilder:
    def __init__(self, scene):
        self.scene = scene
        scene.setSceneRect(0, 0, MAX_BARS * 100, (NOTE_MAX + 1) * NOTE_HEIGHT)
    def build_grid(self):
        for pitch in range (NOTE_MAX + 1):
            y = (NOTE_MAX - pitch) * NOTE_HEIGHT
            line = QGraphicsLineItem(0, y, MAX_BARS * 100, y)
            line.setPen(QPen(QColor(60, 60, 60)))
            self.scene.addItem(line)
        for bar in range (MAX_BARS + 1):
            x = bar * 100
            line = QGraphicsLineItem(x, 0, x, (NOTE_MAX + 1) * NOTE_HEIGHT)
            if bar % 4 == 1 and bar != 1:
                line.setPen(QPen(QColor(80, 80, 80), 2))
            else:
                line.setPen(QColor(70, 70, 70))
            self.scene.addItem(line)

    def build_timeline(self):
        timeline_height = 20
        rect = QGraphicsRectItem(0, 0, MAX_BARS * 100, timeline_height)
        rect.setPen(QPen(QColor(30, 30, 30)))
        rect.setBrush(QBrush(QColor(30, 30, 30)))
        self.scene.addItem(rect)

        for bar in range(MAX_BARS + 1):
            x = bar * 100
            text = QGraphicsTextItem(f"{bar}")

            if x > MAX_BARS * 100 + 50:
                continue

            text.setPos(QPointF(x, timeline_height - 20))
            self.scene.addItem(text)
            text.setFlag(QGraphicsPathItem.GraphicsItemFlag.ItemIgnoresTransformations, True)

    def build_playhead(self):
        path = QPainterPath()
        playhead = QGraphicsPathItem()

        path.addPolygon(QPolygonF([QPointF(-5, 0), QPointF(+5, 0), QPointF(0, 5)]))
        path.closeSubpath()
        path.moveTo(0, 0)
        path.lineTo(0, (NOTE_MAX + 1) * NOTE_HEIGHT)
        playhead.setPath(path)

        playhead.setPen(QPen(QColor(255, 0, 0), 2))
        playhead.setBrush(QBrush(QColor(255, 0, 0)))
        
        playhead.setPos(0, 0)
        self.scene.addItem(playhead)

        playhead.setFlag(QGraphicsPathItem.GraphicsItemFlag.ItemIgnoresTransformations, True)
        return playhead

    def build_note(self, note):
        item = NoteItem(note)
        item.note_data = note
        self.scene.addItem(item)
        return item

    def update_note(note):
        x = note.start * 100
        y = (NOTE_MAX - note.pitch) * NOTE_HEIGHT
        w = note.duration * 100
        h = NOTE_HEIGHT
        note.item.setRect(0, 0, w, h)
        note.item.setPos(x, y)
        note.bounds = QRectF(x, y, w, h)
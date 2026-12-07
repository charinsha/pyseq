from PyQt6.QtWidgets import QInputDialog, QGraphicsView
from PyQt6.QtCore import Qt, QPointF, QRectF
from constants import (
    MAX_ZOOM_X,
    MIN_ZOOM_X,
    NOTE_HEIGHT,
    NOTE_MIN,
    NOTE_MAX,
    KEYBOARD_WIDTH,
    MAX_BARS,
    SNAP_PIANOROLL_DIV,
)
from model.note import Note
from pianoroll.scene_builder import SceneBuilder

class PianorollInputHandler:
    def __init__(self, widget):
        self.pianoroll = widget
        self.pianoroll.is_dragging = False
        self.last_mouse_pos = QPointF()
        
    def movePlayhead(self, pos):
        if pos.y() < 20 and pos.x() > 0:
            #клик по таймлайну = перемещаем ползунок
            scene_pos = self.pianoroll.mapToScene(pos.toPoint())
            self.pianoroll.playhead_item.setPos(scene_pos.x(),
                                                 self.pianoroll.playhead_item.y())

    def keyPressEvent(self, event):
        scene_pos = self.pianoroll.mapToScene(self.last_mouse_pos.toPoint())
        if self.pianoroll.selected:
            note = self.pianoroll.selected

        if event.key() == Qt.Key.Key_Space:
            self.pianoroll.is_playing = not self.pianoroll.is_playing
            for note in self.pianoroll.notes:
                self.pianoroll.generator.stop_note(note.pitch)
                note.is_playing = False
        elif event.key() == Qt.Key.Key_Delete:
            for item in self.pianoroll.scene.selectedItems():
                note = getattr(item, 'note_data', None)
                if note is not None and note in self.pianoroll.notes:
                    self.pianoroll.notes.remove(note)
                self.pianoroll.scene.removeItem(item)

            self.pianoroll.selected = None

        elif event.key() == Qt.Key.Key_Up and self.pianoroll.selected:
            for item in self.pianoroll.scene.selectedItems():
                note = getattr(item, 'note_data', None)
                if note is not None and note.pitch < NOTE_MAX:
                    note.pitch += 1
                    SceneBuilder.update_note(note)

        elif event.key() == Qt.Key.Key_Down and self.pianoroll.selected:
            for item in self.pianoroll.scene.selectedItems():
                note = getattr(item, 'note_data', None)
                if note is not None and note.pitch > NOTE_MIN:
                    note.pitch -= 1
                    SceneBuilder.update_note(note)

        elif event.key() == Qt.Key.Key_Left and self.pianoroll.selected:
            for item in self.pianoroll.scene.selectedItems():
                note = getattr(item, 'note_data', None)
                if note is not None:
                    note.start = max(0, note.start - 0.25)
                    SceneBuilder.update_note(note)

        elif event.key() == Qt.Key.Key_Right and self.pianoroll.selected:
            for item in self.pianoroll.scene.selectedItems():
                note = getattr(item, 'note_data', None)
                if note is not None:
                    note.start += 0.25
                    SceneBuilder.update_note(note)

        elif event.key() == Qt.Key.Key_S and self.pianoroll.selected:
            new_duration = scene_pos.x()/100 - note.start
            new_duration = new_duration//(1/SNAP_PIANOROLL_DIV)/SNAP_PIANOROLL_DIV
            if new_duration <= 0:
                new_duration = 1/SNAP_PIANOROLL_DIV
            self.pianoroll.selected.duration = new_duration
        if self.pianoroll.selected:
            SceneBuilder.update_note(self.pianoroll.selected)

        if Qt.Key.Key_1 <= event.key() <= Qt.Key.Key_9:
            self.pianoroll.set_current_track(event.key() - Qt.Key.Key_1)
        elif event.key() == Qt.Key.Key_0:
            self.pianoroll.set_current_track(9)

        self.pianoroll.update()

    def mousePressEvent(self, event):
        scene_pos = self.pianoroll.mapToScene(self.last_mouse_pos.toPoint())
        pos = event.position()

        if event.button() == Qt.MouseButton.LeftButton:
            if pos.y() < 20:
                self.pianoroll.selected = None
                self.pianoroll.update()
                self.movePlayhead(pos)
                self.pianoroll.is_dragging = True
                return
            
            #ищем есть ли нота под курсором
            note = self.note_at(scene_pos)
            if note is not None: 
                self.pianoroll.selected = note
                # item.setBrush(Qt.GlobalColor.white) лень искать как обновлять цвет
                self.pianoroll.update()
                return
                
            # если нет — создаём
            note_pitch = NOTE_MAX - int(scene_pos.y() / NOTE_HEIGHT)
            scene_pos = self.pianoroll.mapToScene(pos.toPoint())
            start = scene_pos.x()/100

            if NOTE_MIN <= note_pitch <= NOTE_MAX and start >= 0:
                note = Note(note_pitch, start, 0.25)
                self.pianoroll.notes.append(note)
                SceneBuilder.build_note(self.pianoroll.builder, note)
                self.pianoroll.selected = note
                self.pianoroll.update()


        elif event.button() == Qt.MouseButton.RightButton:
            scene_pos = self.pianoroll.mapToScene(pos.toPoint())
            note = self.note_at(scene_pos)
            if note is not None:
                # удалить из модели
                if note in self.pianoroll.notes:
                    self.pianoroll.notes.remove(note)
                # удалить из сцены
                if note.item is not None:
                    self.pianoroll.scene.removeItem(note.item)
                    note.item = None
                # сбросить selected
                if self.pianoroll.selected == note:
                    self.pianoroll.selected = None
                self.pianoroll.update()
            else:
                self.pianoroll.selected = None
                self.pianoroll.update()

    def mouseDoubleClickEvent(self, event):
        pos = event.position()
        if pos.x() < KEYBOARD_WIDTH:
            return

        if event.button() == Qt.MouseButton.LeftButton:
            scene_pos = self.pianoroll.mapToScene(pos.toPoint())
            note = self.note_at(scene_pos)
            if note is None:
                return

            value, ok = QInputDialog.getInt(
                self.pianoroll, "Velocity",
                "Enter velocity (0-127):",
                note.velocity, 0, 127
            )
            if ok:
                note.velocity = value
                self.pianoroll.update()

            value, ok = QInputDialog.getDouble(
                self.pianoroll, "Duration",
                "Enter duration (0-127):",
                note.duration, 0, 127, 2
            )
            if ok:
                note.duration = value
                SceneBuilder.update_note(note) 
                self.pianoroll.update()
                

    def wheelEvent(self, event):
        
        pos = event.position()
        delta = event.angleDelta().y()

        if event.modifiers() & Qt.KeyboardModifier.ControlModifier:
            current_zoom = self.pianoroll.transform().m11()  # текущий масштаб по оси X
            factor = 1.2 if delta > 0 else 1.0 / 1.2
            new_zoom = current_zoom * factor
            if MIN_ZOOM_X <= new_zoom <= MAX_ZOOM_X:
                self.pianoroll.scale(factor, 1.0)

        elif event.modifiers() & Qt.KeyboardModifier.ShiftModifier:
            hbar = self.pianoroll.horizontalScrollBar()
            #shift+колесо = горизонтальный скролл
            hbar.setValue(hbar.value() - delta)
        elif pos.y() < 20:
            hbar = self.pianoroll.horizontalScrollBar()
            #курсор над таймлайном = горизонтальный скролл
            hbar.setValue(hbar.value() - delta)
        else:
            #колесо — вертикальный скролл
            vbar = self.pianoroll.verticalScrollBar()
            vbar.setValue(vbar.value() - delta)
            self.pianoroll.keyboard.set_scroll_y(vbar.value())
            print(f"vbar.value(): {vbar.value()}")

        self.pianoroll.update()


    def mouseMoveEvent(self, event):
        self.last_mouse_pos = event.position()
        pos = event.position()

        if self.pianoroll.is_dragging:
            self.movePlayhead(pos)

    def mouseReleaseEvent(self, event):
        self.pianoroll.update()
        scene_pos = self.pianoroll.mapToScene(self.last_mouse_pos.toPoint())
        self.pianoroll.is_dragging = False
        if self.pianoroll.selected:
            note = self.pianoroll.selected
            item = note.item
            note.start = item.pos().x()/100
            note.pitch = NOTE_MAX - int(item.pos().y() / NOTE_HEIGHT)

    def note_at(self, scene_pos):
        for item in self.pianoroll.scene.items(scene_pos):
            note = getattr(item, 'note_data', None)
            if note is not None:
                return note
        return None



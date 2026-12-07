from PyQt6.QtWidgets import QGraphicsView, QGraphicsScene
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QPainter
from audio.generator import Generator

from model import project
from pianoroll import keyboard
from pianoroll.pianoroll_input_events import PianorollInputHandler
from pianoroll.scene_builder import NoteItem, SceneBuilder

class Pianoroll(QGraphicsView):
    """
    Виджет Pianoroll 

    :ivar generator: генератор синусоиды
    :vartype generator: Generator
    :ivar notes: список нот в пианоролле
    :vartype notes: list[Note]
    :ivar selected: выбранная нота (или None)
    :vartype selected: Note | None
    :ivar is_dragging: флаг режима перетаскивания 
    :vartype is_dragging: bool
    :ivar drag_offset: смещение курсора относительно верхнего левого угла ноты
    :vartype drag_offset: QPointF
    :ivar zoom_x: коэффициент горизонтального зума (пикселей на такт)
    :vartype zoom_x: float
    :ivar scroll_x: горизонтальный скролл (в тактах)
    :vartype scroll_x: float
    :ivar scroll_y: вертикальный скролл (в пикселях)
    :vartype scroll_y: float
    :ivar playhead: текущая позиция воспроизведения (в тактах)
    :vartype playhead: float
    :ivar bpm: темп проекта (удары в минуту)
    :vartype bpm: float
    :ivar is_playing: флаг воспроизведения
    :vartype is_playing: bool
    :ivar input_handler: обработчик событий ввода
    :vartype input_handler: PianorollInputHandler
    """
    def __init__(self, project):
        super().__init__()

        self.project = project
    
        self.scene = QGraphicsScene(self)
        self.setScene(self.scene)
        self.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)

        self.setRenderHint(QPainter.RenderHint.Antialiasing)
        self.setDragMode(QGraphicsView.DragMode.RubberBandDrag)

        self.builder = SceneBuilder(self.scene)
        self.builder.build_grid()
        self.builder.build_timeline()
        self.keyboard = keyboard.KeyboardWidget(self)
        self.scene.selectionChanged.connect(self.on_selection_changed)
        self.notes_items = []
        self.generator = Generator()
        self.selected = None
        self.is_dragging = False 
        self.playhead = 0.0
        self.playhead_item = self.builder.build_playhead()
        self.bpm = 120.0
        self.is_playing = False
        self.setMinimumSize(1000, 700)
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self.setMouseTracking(True)
        self.timer = QTimer()
        self.timer.timeout.connect(self.tick)
        self.timer.start(16)
        self.input_handler = PianorollInputHandler(self)
        self.verticalScrollBar().valueChanged.connect(self.on_vscroll)

    @property
    def notes(self):
        return self.project.current_track.notes

    def set_current_track(self, index):
        if index == self.project.current_track_index:
            return

        # 1. убрать NoteItem старого трека из сцены
        for note in self.project.current_track.notes:
            if note.item is not None:
                self.scene.removeItem(note.item)
                note.item = None

        # 2. сменить трек в модели
        self.project.set_current_track(index)

        # 3. создать NoteItem для нот нового трека
        for note in self.project.current_track.notes:
            item = NoteItem(note)
            item.note_data = note
            self.scene.addItem(item)

        # 4. сбросить выбор
        self.selected = None
        self.update()
    
    def keyPressEvent(self, event):
        self.input_handler.keyPressEvent(event)

    def mousePressEvent(self, event):
        if event.position().y() < 20:
            self.setDragMode(QGraphicsView.DragMode.NoDrag)
        else:
            self.setDragMode(QGraphicsView.DragMode.RubberBandDrag)
        self.input_handler.mousePressEvent(event)
        super().mousePressEvent(event)

    def mouseDoubleClickEvent(self, event):
        self.input_handler.mouseDoubleClickEvent(event)

    def wheelEvent(self, event):
        self.input_handler.wheelEvent(event)

    def mouseMoveEvent(self, event):
        self.input_handler.mouseMoveEvent(event)
        super().mouseMoveEvent(event)
        
    def mouseReleaseEvent(self, event):
        self.input_handler.mouseReleaseEvent(event)
        super().mouseReleaseEvent(event)

    #ползунок проходит такт за 2 секунды при 120 bpm
    def tick(self):
            if self.is_playing:
                self.playhead_item.setPos(self.playhead_item.x() + 0.8 * self.bpm / 120.0, self.playhead_item.y())
                self.playhead=self.playhead_item.x()/100
                for note in self.notes:
                    print(f"{note.start},{note.duration}")
                    if note.start <= self.playhead <= note.start + note.duration:
                        if not note.is_playing and self.is_dragging == False:
                            self.generator.play_note(note.pitch)
                            note.is_playing = True
                    else:
                        note.is_playing = False
                        self.generator.stop_note(note.pitch)
            self.update()

    def on_vscroll(self, value):
        if self.keyboard:
            self.keyboard.set_scroll_y(value)

    def on_selection_changed(self):
        items = self.scene.selectedItems()
        if items and hasattr(items[0], 'note_data'):
            self.selected = items[0].note_data
        else:
            self.selected = None

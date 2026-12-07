from PyQt6.QtWidgets import QWidget, QVBoxLayout, QPushButton, QListWidget, QListWidgetItem
from PyQt6.QtCore import Qt

from pianoroll import pianoroll

class ChannelRackWidget(QWidget):
    def __init__(self, pianoroll):
        super().__init__()
        self.pianoroll = pianoroll
        self.setFixedWidth(120)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        self.list = QListWidget()
        layout.addWidget(self.list)

        # заполняем треки
        for track in pianoroll.project.tracks:
            item = QListWidgetItem(track.name)
            item.setData(Qt.ItemDataRole.UserRole, track.index)
            self.list.addItem(item)

        self.list.setCurrentRow(pianoroll.project.current_track_index)
        self.list.currentRowChanged.connect(self.on_row_changed)

    def on_row_changed(self, row):
        if row < 0:
            return
        self.pianoroll.set_current_track(row)
        for note in self.pianoroll.notes:
            note.is_playing = False
            self.pianoroll.generator.stop_note(note.pitch) 
            print(f"Stopped note {note.pitch} due to track change")

    def refresh(self):
        self.list.blockSignals(True)
        self.list.setCurrentRow(self.pianoroll.project.current_track_index)
        self.list.blockSignals(False)
import sys
from PyQt6.QtWidgets import QApplication, QGridLayout, QMainWindow, QWidget
from model.project import Project
from pianoroll.channel_rack import ChannelRackWidget
from pianoroll.pianoroll import Pianoroll
from pianoroll.keyboard import KeyboardWidget

class MainWindow(QWidget):
    def __init__(self):
        super().__init__()

        self.project = Project()
        self.pianoroll = Pianoroll(self.project)
        self.keyboard = KeyboardWidget(self.pianoroll) 
        self.pianoroll.keyboard = self.keyboard
        self.tracks = ChannelRackWidget(self.pianoroll)
        
        layout = QGridLayout(self)
        layout.setSpacing(0)
        layout.setContentsMargins(0, 0, 0, 0)

        layout.addWidget(self.tracks, 1, 0) 
        layout.addWidget(self.keyboard, 1, 1)
        layout.addWidget(self.pianoroll, 1, 2)

if __name__ == '__main__':
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())
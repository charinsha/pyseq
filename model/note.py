from PyQt6.QtCore import QRectF

class Note:
    def __init__(self, pitch, start, duration, velocity=100):
        self.pitch = pitch          # MIDI-нота (0-127)
        self.start = start          # время начала в долях
        self.duration = duration    # длительность в долях
        self.velocity = velocity    # 0-127 интенсивность ноты
        self.is_playing = False          # играет ли нота в данный момент
        self.item = None # ссылка на объект сцены
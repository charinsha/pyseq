class Track:
    def __init__(self, index, name=None):
        self.index = index
        self.name = name or f"Track {index + 1}"
        self.notes = []
        self.muted = False
        self.visible = True
from model.track import Track

class Project:
    def __init__(self, num_tracks=16):
        self.tracks = [Track(i) for i in range(num_tracks)]
        self.current_track_index = 0
        self.bpm = 120.0

    @property
    def current_track(self):
        return self.tracks[self.current_track_index]

    def set_current_track(self, index):
        if 0 <= index < len(self.tracks):
            self.current_track_index = index
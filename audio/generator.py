import sounddevice as sd
import numpy as np
import threading

class Generator:
    def __init__(self):
        self.sample_rate = 44100
        self.active_notes = {}
        self.lock = threading.Lock()
        
        self.stream = sd.OutputStream(
            samplerate=self.sample_rate,
            channels=1,
            callback=self.audio_callback,
            blocksize=512
        )
        self.stream.start()

    def play_note(self, pitch):
        frequency = 440.0 * (2 ** ((pitch - 69) / 12.0))
        with self.lock:
            self.active_notes[pitch] = {"phase": 0.0, "freq": frequency}

    def stop_note(self, pitch):
        with self.lock:
            if pitch in self.active_notes:
                del self.active_notes[pitch]

    def audio_callback(self, outdata, frames, time, status):
        if status:
            print(status)
            
        mix = np.zeros((frames, 1), dtype=np.float32)
        
        with self.lock:
            for pitch, data in self.active_notes.items():
                freq = data["freq"]
                phase = data["phase"]
                
                t = np.arange(frames) / self.sample_rate
                audio = 0.1 * np.sin(2 * np.pi * (freq * t + phase))
                
                mix[:, 0] += audio
                
                data["phase"] = (phase + freq * frames / self.sample_rate) % 1.0
                
        np.clip(mix, -1.0, 1.0, out=mix)
        outdata[:] = mix

    def close(self):
        self.stream.stop()
        self.stream.close()
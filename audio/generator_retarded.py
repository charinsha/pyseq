import sounddevice as sd
import numpy as np

class Generator:
    def __init__(self):
        """
        :ivar sample_rate: частота дискретизации (Гц)
        :vartype sample_rate: int
        :ivar active_voices: словарь активных голосов (нот)
        :vartype active_voices: dict
        
        """
        self.sample_rate = 44100
        self.active_voices = {}

        # self.stream = sd.OutputStream(
        #     samplerate=self.sample_rate,
        #     channels=1,
        #     callback=self.audio_callback,
        #     blocksize=512 
        # )
        # self.stream.start()

    def play_note(self, pitch, duration):
        """
        :param pitch: высота ноты в MIDI (0-127)
        :param duration: длительность ноты в секундах
        
        """
        duration *=2
        frequency = 440.0 * (2 ** ((pitch - 69) / 12.0))
        t = np.linspace(0, duration, int(self.sample_rate * duration), False)
        
        audio = 1 * np.sin(2 * np.pi * frequency * t)
        
        self.active_voices[pitch] = True
        sd.play(audio, self.sample_rate, blocking=False)

    def stop_note(self, pitch):
        """
        :param pitch: высота ноты в MIDI (0-127)
        :vartype pitch: int
    
        """
        if pitch in self.active_voices:
            del self.active_voices[pitch]
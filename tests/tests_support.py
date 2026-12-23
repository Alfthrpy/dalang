import numpy as np


class Fake:
    sample_rate = 1000

    def __init__(self):
        self.calls, self.emotions = [], []

    def synthesize(self, text, voice, speed, emotion="netral"):
        self.calls.append((text, voice, speed))
        self.emotions.append(emotion)
        if text == "rusak":
            raise RuntimeError("gagal sintesis")
        level = 0.5 if voice == "M2" else 0.05
        silence = np.zeros(300)
        return np.concatenate([silence, level * np.sin(np.arange(1000) * 0.7), silence])

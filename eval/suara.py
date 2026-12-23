"""Ukur nada median tiap suara bawaan: python eval/suara.py"""
from pathlib import Path
import numpy as np
from supertonic import TTS
root = Path(__file__).resolve().parent.parent
m = TTS(model_dir=root / "models/supertonic-3", auto_download=False, intra_op_num_threads=2, inter_op_num_threads=1)
sr = m.sample_rate
text = "Malam itu angin bertiup kencang, dan kami berjalan pelan menuju rumah."

def median_pitch(x):
    n, h, lo, hi, found = int(.04 * sr), int(.02 * sr), int(sr / 400), int(sr / 70), []
    for i in range(0, len(x) - n, h):
        f = x[i:i + n] - x[i:i + n].mean()
        e = (f * f).sum()
        if e / n < 1e-4:
            continue
        s = np.fft.rfft(f, 2 * n)
        ac = np.fft.irfft(s * s.conj())[: hi + 1] / e
        k = lo + ac[lo:].argmax()
        if ac[k] > .5:
            found.append(sr / k)
    return np.median(found)

for v in [f"{g}{i}" for g in "FM" for i in range(1, 6)]:
    np.random.seed(1)
    x = m.synthesize(text, voice_style=m.get_voice_style(v), lang="id", total_steps=5)[0].squeeze()
    print(v, round(float(median_pitch(x))))

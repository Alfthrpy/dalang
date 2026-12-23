"""Percobaan: bisakah akting ditambahkan sesudah sintesis? Tiap dialog diputar asli lalu dipoles (WORLD).
"""
from pathlib import Path
import numpy as np, pyworld as pw, soundfile as sf
from dalang.engine import Supertonic
from dalang.render import polish

root = Path(__file__).resolve().parent.parent
e = Supertonic()

def act(x, sr, shift=0, spread=1.0, stretch=1.0, gain=1.0, tremble=0.0, rise=0.0):
    """shift/rise dalam semitone, spread = lebar naik-turun nada, stretch > 1 = lebih lambat."""
    x = x.astype(np.float64)
    f0, sp, ap = pw.wav2world(x, sr)
    idx = np.clip((np.arange(int(len(f0) * stretch)) / stretch).astype(int), 0, len(f0) - 1)
    f0, sp, ap = f0[idx].copy(), np.ascontiguousarray(sp[idx]), np.ascontiguousarray(ap[idx])
    v = f0 > 0
    mid = np.median(f0[v])
    t = np.arange(len(f0)) * 0.005
    semi = 12 * np.log2(f0[v] / mid) * spread + shift + rise * (t[v] / t[-1]) + tremble * np.sin(2 * np.pi * 6 * t[v])
    f0[v] = mid * 2 ** (semi / 12)
    return (pw.synthesize(f0, sp, ap, sr) * gain).astype(np.float32)

SCENE = [  # teks, suara, tempo, poles
    ("Kakek, suara apa itu?", "M1", 0.95, dict(shift=2, spread=1.4, stretch=1.12, gain=0.75, tremble=0.35, rise=2)),
    ("Tenang, Nak. Itu cuma burung hantu.", "M3", 0.92, dict(shift=-1.5, spread=1.25, stretch=1.1, gain=0.85)),
    ("Kakek, lari! Cepat, lari!", "M1", 1.2, dict(shift=4, spread=1.6, stretch=0.9, gain=1.5)),
]
sr = e.sample_rate
gap = lambda s: np.zeros(int(s * sr), np.float32)
parts = []
for i, (text, voice, speed, fx) in enumerate(SCENE):
    np.random.seed(i)
    x = polish(e.synthesize(text, voice, speed), sr)
    y = act(x, sr, **fx)
    parts += [x, gap(0.7), y, gap(1.6)]
out = root / "out/kirim"; out.mkdir(parents=True, exist_ok=True)
y = np.concatenate(parts); sf.write(out / "3-asli-lalu-dipoles.wav", y / max(1, np.abs(y).max() / 0.98), sr)
print(round(len(y) / sr, 1), "detik")

"""Akting sesudah sintesis: nada, tempo, tenaga, dan penekanan kata (vocoder WORLD)."""
import warnings

import numpy as np

with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    import pyworld as pw

# shift/rise: semitone; spread: lebar naik-turun nada; stretch > 1: lebih lambat; tremble: getar (semitone)
EMOTIONS = {
    "netral": {},
    "takut": dict(shift=2, spread=1.4, stretch=1.12, gain=0.75, tremble=0.35, rise=2),
    "tenang": dict(shift=-1.5, spread=1.25, stretch=1.1, gain=0.85),
    "panik": dict(shift=4, spread=1.6, stretch=0.9, gain=1.5),
    "senang": {},  # tanpa olahan: dibuat lewat gaya suara di engine.py (tiket 014)
    "sedih": dict(shift=-1.5, spread=0.7, stretch=1.15, gain=0.8),
    "marah": dict(shift=0.5, spread=1.5, stretch=0.93, gain=1.45),
}
DIDENGAR = ("takut", "tenang", "panik", "senang")  # sudah dinilai telinga pemilik; yang lain belum
ALIAS = {"khawatir": "takut", "semangat": "senang"}
EMPHASIS = dict(shift=2.5, gain=1.35, stretch=1.2)
FRAME = 0.005  # detik per frame WORLD


def _ramp(n: int, spans: list[tuple[float, float]]) -> np.ndarray:
    """1 di dalam rentang kata yang ditekankan, 0 di luar, dengan tepi halus 40 ms."""
    mask = np.zeros(n)
    for start, end in spans:
        mask[max(0, int(start / FRAME)): int(end / FRAME) + 1] = 1
    width = 8
    padded = np.pad(mask, width, mode="edge")
    return np.convolve(padded, np.ones(width) / width, mode="same")[width:-width]


def retune(x: np.ndarray, sr: int, median_hz: float) -> np.ndarray:
    """Geser seluruh nada ke median tertentu; bentuk naik-turun dan warna suara tetap."""
    wide = x.astype(np.float64)
    f0, t = pw.harvest(wide, sr, f0_floor=70, f0_ceil=500, frame_period=FRAME * 1000)
    if not (f0 > 0).any():
        return x
    sp, ap = pw.cheaptrick(wide, f0, t, sr), pw.d4c(wide, f0, t, sr)
    return pw.synthesize(f0 * median_hz / np.median(f0[f0 > 0]), sp, ap, sr, FRAME * 1000).astype(np.float32)


def median_pitch(x: np.ndarray, sr: int) -> float:
    f0, _ = pw.harvest(x.astype(np.float64), sr, f0_floor=70, f0_ceil=500, frame_period=FRAME * 1000)
    return float(np.median(f0[f0 > 0]))


def shape(x: np.ndarray, sr: int, emotion: str = "netral", spans: list[tuple[float, float]] = ()) -> np.ndarray:
    style = EMOTIONS[emotion]
    if not style and not spans:
        return x  # tanpa vocoder, tanpa penurunan mutu
    f0, sp, ap = pw.wav2world(x.astype(np.float64), sr)
    weight = _ramp(len(f0), list(spans))

    # peta waktu: tiap frame masukan memakan `rate` frame keluaran
    rate = style.get("stretch", 1.0) * (1 + weight * (EMPHASIS["stretch"] - 1))
    position = np.concatenate([[0], np.cumsum(rate)])
    index = np.clip(np.interp(np.arange(int(position[-1])), position, np.arange(len(f0) + 1)).astype(int), 0, len(f0) - 1)
    f0, sp, ap, weight = f0[index].copy(), np.ascontiguousarray(sp[index]), np.ascontiguousarray(ap[index]), weight[index]

    voiced = f0 > 0
    if voiced.any():
        t = np.arange(len(f0)) * FRAME
        mid = np.median(f0[voiced])
        semitone = (12 * np.log2(f0[voiced] / mid) * style.get("spread", 1.0) + style.get("shift", 0)
                    + style.get("rise", 0) * t[voiced] / t[-1]
                    + style.get("tremble", 0) * np.sin(2 * np.pi * 6 * t[voiced])
                    + weight[voiced] * EMPHASIS["shift"])
        f0[voiced] = mid * 2 ** (semitone / 12)

    y = pw.synthesize(f0, sp, ap, sr)
    gain = style.get("gain", 1.0) * (1 + weight * (EMPHASIS["gain"] - 1))
    y = y * np.interp(np.arange(len(y)) / sr, np.arange(len(gain)) * FRAME, gain)
    return y.astype(np.float32)

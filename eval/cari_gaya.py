"""Banyak campuran gaya untuk satu emosi; yang menjanjikan dikirim ke telinga pemilik.
Keluaran out/kirim/13-cari-marah.wav dan bobot tiap kandidat di out/cari-marah.json."""
import json, warnings; warnings.simplefilter("ignore")
import numpy as np, soundfile as sf, pyworld as pw
from supertonic import Style
from dalang.dsp import retune, shape, median_pitch
from dalang.engine import Supertonic, NETRAL
from dalang.judge import Judge, cer
from dalang.render import polish

engine, judge = Supertonic(), Judge(); tts = engine._tts; sr = engine.sample_rate
TEKS = "Sudah kubilang jangan sentuh barangku! Keluar dari sini sekarang juga!"
base = tts.get_voice_style("F1")
# arah diambil dari campuran sesama jenis dikurangi satu suara acuannya, supaya F1 tidak berubah jenis
POOL = {g: [tts.get_voice_style(f"{g}{i}") for i in range(1, 6)] for g in "FM"}

def gaya(g, w, kuat):
    def moved(part):
        mix = sum(a * getattr(s, part) for a, s in zip(w, POOL[g]))
        return (getattr(base, part) + kuat * (mix - getattr(POOL[g][0], part))).astype(np.float32)
    return Style(moved("ttl"), moved("dp"))

def run(text, style, speed=1.05):
    np.random.seed(5)
    return tts.synthesize(text, voice_style=style, lang="id", speed=speed, total_steps=engine.steps)[0].squeeze()

khas = median_pitch(run(NETRAL, base), sr)

def ciri(x):
    """terang (energi 1-5 kHz dibanding di bawahnya), hentakan (ragam tenaga), durasi"""
    x = polish(x, sr)
    frames = x[: len(x) // 1024 * 1024].reshape(-1, 1024)
    keras = frames[np.sqrt((frames ** 2).mean(1)) > 0.02]
    p = (np.abs(np.fft.rfft(keras * np.hanning(1024))) ** 2).sum(0); hz = np.fft.rfftfreq(1024, 1 / sr)
    db = 10 * np.log10((keras ** 2).mean(1))
    return [10 * np.log10(p[(hz > 1000) & (hz < 5000)].sum() / p[(hz > 50) & (hz <= 1000)].sum()), db.std(), len(x) / sr]

rng = np.random.default_rng(1); kandidat = []
for i in range(40):
    g = "FM"[i % 2]; w = rng.normal(0, 0.7, 5); w += (1 - w.sum()) / 5; kuat = float(rng.choice([0.5, 0.75]))
    x = run(TEKS, gaya(g, w, kuat))
    geser = 12 * np.log2(median_pitch(x, sr) / khas)
    if abs(geser) > 6:  # digeser terlalu jauh biasanya terdengar lain orang
        continue
    y = retune(x, sr, khas)
    kandidat.append(dict(g=g, w=np.round(w, 2).tolist(), kuat=kuat, x=y, ciri=ciri(y)))
heard = judge.transcribe_all([(k["x"], sr) for k in kandidat], judge.second_dir)
for k, words in zip(kandidat, heard):
    k["cer"] = cer(TEKS, " ".join(t for t, _, _ in words))
lolos = [k for k in kandidat if k["cer"] <= 0.15]
C = np.array([k["ciri"] for k in lolos]); z = (C - C.mean(0)) / C.std(0)
for k, s in zip(lolos, z[:, 0] + z[:, 1] - z[:, 2]):  # tebakan ciri marah: terang, menghentak, cepat
    k["skor"] = float(s)
pilih = []
for k in sorted(lolos, key=lambda k: -k["skor"]):
    jauh = all(k["g"] != p["g"] or np.linalg.norm(np.subtract(k["w"], p["w"])) > 1.0 for p in pilih)
    if jauh and len(pilih) < 5:
        pilih.append(k)
print(f"dibuat 40, pitch wajar {len(kandidat)}, kata utuh {len(lolos)}, dipilih {len(pilih)}")

polos = run(TEKS, base)
isi = [polos, shape(polish(polos, sr), sr, "marah")] + [k["x"] for k in pilih]
angka = ["Satu.", "Dua.", "Tiga.", "Empat.", "Lima.", "Enam.", "Tujuh."]
gap = np.zeros(int(0.7 * sr), np.float32); parts = []
for n, x in zip(angka, isi):
    y = polish(x, sr)
    if n == "Dua.":  # olahan "marah" yang sekarang memang lebih keras
        y = np.clip(y * 1.45, -0.98, 0.98)
    parts += [polish(run(n, base), sr), gap, y, gap, gap]
sf.write("out/kirim/13-cari-marah.wav", np.concatenate(parts), sr)
json.dump({str(n + 3): {a: k[a] for a in ("g", "w", "kuat", "ciri", "cer")} for n, k in enumerate(pilih)},
          open("out/cari-marah.json", "w"), indent=1, default=float)

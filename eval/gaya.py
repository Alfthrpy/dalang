"""Coba menggeser gaya suara Supertonic (vektor style) dan pancingan; keluaran out/kirim/9-gaya-suara.wav."""
import warnings; warnings.simplefilter("ignore")
import numpy as np, soundfile as sf, pyworld as pw
from supertonic import Style
from dalang.engine import Supertonic, VOICES
from dalang.judge import Judge, canonical, cer
from dalang.render import polish

engine, judge = Supertonic(), Judge(); tts = engine._tts; sr = engine.sample_rate
styles = {v: tts.get_voice_style(v) for v in VOICES}
F = [v for v in VOICES if v[0] == "F"]
mean_ttl = np.mean([styles[v].ttl for v in F], axis=0); mean_dp = np.mean([styles[v].dp for v in F], axis=0)

def run(text, style, speed=1.05, seed=3):
    np.random.seed(seed)
    return tts.synthesize(text, voice_style=style, lang="id", speed=speed, total_steps=engine.steps)[0].squeeze()

def ukur(x):
    f, _ = pw.harvest(x.astype(float), sr, f0_floor=70, f0_ceil=500, frame_period=5)
    st = 12 * np.log2(f[f > 0] / np.median(f[f > 0]))
    return f"rentang nada {np.ptp(np.percentile(st, [5, 95])):4.1f} st, median {np.median(f[f>0]):3.0f} Hz, {len(x)/sr:.1f} dtk"

def kuat(a):  # perbesar ciri F1 menjauhi rata-rata suara perempuan
    return Style(mean_ttl + a * (styles["F1"].ttl - mean_ttl), mean_dp + a * (styles["F1"].dp - mean_dp))

target = "Jangan mendekat! Aku sudah bilang, jangan mendekat!"
def pancing():
    awal = "Tidak!! Pergi!! Dia berteriak histeris!!"
    x = run(f"{awal} {target}", styles["F1"])
    words = judge.transcribe_all([(x, sr)], judge.second_dir)[0]
    k = next(i for i, (w, _, _) in enumerate(words) if i > 2 and canonical(w).startswith("jang"))
    mulai = (words[k - 1][2] + words[k][1]) / 2
    return x[int(mulai * sr):]

hasil = [("Satu.", "polos", run(target, styles["F1"])),
         ("Dua.", "dipancing kalimat emosional lalu dipotong", pancing()),
         ("Tiga.", "gaya suara diperkuat 1,6x", run(target, kuat(1.6))),
         ("Empat.", "gaya suara diperkuat 2,2x", run(target, kuat(2.2)))]
# cari campuran suara perempuan acak (bobot boleh negatif) yang nadanya paling hidup
rng = np.random.default_rng(0); best = None
for i in range(14):
    w = rng.normal(0, 0.7, len(F)); w += (1 - w.sum()) / len(F)
    s = Style(sum(a * styles[v].ttl for a, v in zip(w, F)).astype(np.float32), sum(a * styles[v].dp for a, v in zip(w, F)).astype(np.float32))
    x = run(target, s)
    heard = " ".join(t for t, _, _ in judge.transcribe_all([(x, sr)], judge.second_dir)[0])
    f, _ = pw.harvest(x.astype(float), sr, f0_floor=70, f0_ceil=500, frame_period=5)
    skor = np.std(np.log2(f[f > 0]))
    if cer(target, heard) <= 0.2 and (best is None or skor > best[0]): best = (skor, x, np.round(w, 2))
if best: hasil.append(("Lima.", f"campuran hasil pencarian {best[2]}", best[1]))

gap = np.zeros(int(0.7 * sr), np.float32); parts = []
for angka, nama, x in hasil:
    heard = " ".join(t for t, _, _ in judge.transcribe_all([(x, sr)], judge.second_dir)[0])
    print(angka, nama, "|", ukur(x), "| terdengar:", heard)
    parts += [polish(run(angka, styles["F1"]), sr), gap, polish(x, sr), gap, gap]
sf.write("out/kirim/9-gaya-suara.wav", np.concatenate(parts), sr)

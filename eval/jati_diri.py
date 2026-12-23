"""Emosi campuran gaya (9-gaya-suara nomor 5) tanpa ganti orang; keluaran out/kirim/10-jati-diri.wav."""
import warnings; warnings.simplefilter("ignore")
import numpy as np, soundfile as sf, pyworld as pw
from supertonic import Style
from dalang.engine import Supertonic
from dalang.judge import Judge
from dalang.render import polish

engine, judge = Supertonic(), Judge(); tts = engine._tts; sr = engine.sample_rate
F = [tts.get_voice_style(f"F{i}") for i in range(1, 6)]
W = [0.38, 0.84, -0.82, 0.66, -0.06]
mix_ttl = sum(w * s.ttl for w, s in zip(W, F)).astype(np.float32)
mix_dp = sum(w * s.dp for w, s in zip(W, F)).astype(np.float32)
f1 = F[0]
target = "Jangan mendekat! Aku sudah bilang, jangan mendekat!"

def run(text, ttl, dp):
    np.random.seed(3)
    return tts.synthesize(text, voice_style=Style(ttl, dp), lang="id", speed=1.05, total_steps=engine.steps)[0].squeeze()

def analisis(x):
    x = x.astype(float)
    f0, t = pw.harvest(x, sr, f0_floor=70, f0_ceil=500, frame_period=5)
    return f0, t, x

acuan = run(target, f1.ttl, f1.dp)
f_acuan = analisis(acuan)[0]; median_f1 = np.median(f_acuan[f_acuan > 0])

def turunkan(x):  # geser seluruh nada ke median F1; bentuk naik-turun dan warna suara tetap
    f0, t, x = analisis(x)
    sp, ap = pw.cheaptrick(x, f0, t, sr), pw.d4c(x, f0, t, sr)
    return pw.synthesize(f0 * median_f1 / np.median(f0[f0 > 0]), sp, ap, sr).astype(np.float32)

half_ttl, half_dp = (f1.ttl + mix_ttl) / 2, (f1.dp + mix_dp) / 2
hasil = [("Satu.", "F1 polos", acuan),
         ("Dua.", "campuran penuh", run(target, mix_ttl, mix_dp)),
         ("Tiga.", "campuran penuh, nada dikembalikan", turunkan(run(target, mix_ttl, mix_dp))),
         ("Empat.", "warna F1, irama campuran", run(target, f1.ttl, mix_dp)),
         ("Lima.", "warna campuran, irama F1, nada dikembalikan", turunkan(run(target, mix_ttl, f1.dp))),
         ("Enam.", "setengah campuran, nada dikembalikan", turunkan(run(target, half_ttl, half_dp)))]
gap = np.zeros(int(0.7 * sr), np.float32); parts = []
for angka, nama, x in hasil:
    heard = " ".join(t for t, _, _ in judge.transcribe_all([(x, sr)], judge.second_dir)[0])
    f0 = analisis(x)[0]; v = f0[f0 > 0]
    st = 12 * np.log2(v / np.median(v))
    print(f"{angka} {nama} | median {np.median(v):.0f} Hz, rentang {np.ptp(np.percentile(st, [5, 95])):.1f} st, {len(x)/sr:.1f} dtk | {heard}")
    parts += [polish(run(angka, f1.ttl, f1.dp), sr), gap, polish(x, sr), gap, gap]
sf.write("out/kirim/10-jati-diri.wav", np.concatenate(parts), sr)

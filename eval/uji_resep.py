"""Resep 10-jati-diri nomor 6 pada kalimat dan suara lain; keluaran out/kirim/11-uji-resep.wav."""
import warnings; warnings.simplefilter("ignore")
import numpy as np, soundfile as sf, pyworld as pw
from supertonic import Style
from dalang.engine import Supertonic
from dalang.judge import Judge
from dalang.render import polish

engine, judge = Supertonic(), Judge(); tts = engine._tts; sr = engine.sample_rate
F = [tts.get_voice_style(f"F{i}") for i in range(1, 6)]
W = [0.38, 0.84, -0.82, 0.66, -0.06]
# arah gaya = campuran dikurangi F1; dipakai setengah kekuatan pada suara mana pun
d_ttl = 0.5 * (sum(w * s.ttl for w, s in zip(W, F)) - F[0].ttl)
d_dp = 0.5 * (sum(w * s.dp for w, s in zip(W, F)) - F[0].dp)

def run(text, voice, emosi, seed=3):
    s = tts.get_voice_style(voice)
    if emosi:
        s = Style((s.ttl + d_ttl).astype(np.float32), (s.dp + d_dp).astype(np.float32))
    np.random.seed(seed)
    return tts.synthesize(text, voice_style=s, lang="id", speed=1.05, total_steps=engine.steps)[0].squeeze()

def nada(x):
    x = x.astype(float)
    f0, t = pw.harvest(x, sr, f0_floor=70, f0_ceil=500, frame_period=5)
    return f0, t, x, np.median(f0[f0 > 0])

def geser(x, k):
    f0, t, x, _ = nada(x)
    return pw.synthesize(f0 * k, pw.cheaptrick(x, f0, t, sr), pw.d4c(x, f0, t, sr), sr).astype(np.float32)

# nada tiap kalimat dikembalikan ke nada khas suara itu (seperti nomor 6), bukan digeser angka tetap
NETRAL = "Pagi itu ia berjalan pelan menuju pasar di ujung desa."
khas = {v: nada(run(NETRAL, v, False))[3] for v in ("F1", "M3")}
print("nada khas:", {v: round(float(m)) for v, m in khas.items()})

def kembalikan(x, v):
    return geser(x, khas[v] / nada(x)[3])

uji = [("Satu.", "F1", "Kamu pikir aku tidak tahu? Aku melihat semuanya!"),
       ("Dua.", "F1", "Ibu, lihat! Aku berhasil, aku benar-benar berhasil!"),
       ("Tiga.", "F1", "Kenapa kamu pergi tanpa bilang apa-apa padaku?"),
       ("Empat.", "M3", "Keluar dari rumahku sekarang juga!")]
gap = np.zeros(int(0.7 * sr), np.float32); parts = []
for angka, v, teks in uji:
    polos, emosi = run(teks, v, False, 11), kembalikan(run(teks, v, True, 11), v)
    for nama, x in (("polos", polos), ("resep", emosi)):
        heard = " ".join(t for t, _, _ in judge.transcribe_all([(x, sr)], judge.second_dir)[0])
        f0, _, _, med = nada(x)
        st = 12 * np.log2(f0[f0 > 0] / med)
        print(f"{angka} {v} {nama} | median {med:.0f} Hz, rentang {np.ptp(np.percentile(st, [5, 95])):.1f} st, {len(x)/sr:.1f} dtk | {heard}")
    parts += [polish(run(angka, "F1", False), sr), gap, polish(polos, sr), gap, polish(emosi, sr), gap, gap]
sf.write("out/kirim/11-uji-resep.wav", np.concatenate(parts), sr)

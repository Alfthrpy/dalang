"""Variasi antar-seed dan kontrol yang tersedia: python eval/variasi.py {supertonic|pocket}"""
import os, sys
from pathlib import Path
os.environ["OMP_NUM_THREADS"] = "2"
import numpy as np, soundfile as sf

name = sys.argv[1]; root = Path(__file__).resolve().parent.parent
T = (root / "eval/m0.txt").read_text().splitlines()

def f0(x, sr):
    """Nada (Hz) per 10 ms lewat autokorelasi, hanya frame bersuara."""
    n, h, r = int(.04 * sr), int(.01 * sr), []
    lo, hi = int(sr / 400), int(sr / 70)
    for i in range(0, len(x) - n, h):
        f = x[i:i + n] - x[i:i + n].mean()
        e = (f * f).sum()
        if e / n < 1e-4: continue
        s = np.fft.rfft(f, 2 * n); ac = np.fft.irfft(s * s.conj())[:hi + 1] / e
        k = lo + ac[lo:].argmax()
        if ac[k] > .5: r.append(sr / k)
    return np.array(r)

def show(tag, x, sr):
    p = f0(x, sr); st = 12 * np.log2(p / np.median(p))
    print(f"{name:10} {tag:16} dur={len(x)/sr:5.2f}s nada={np.median(p):4.0f}Hz rentang={np.percentile(st,90)-np.percentile(st,10):4.1f} semitone")
    d = root / "out/variasi"; d.mkdir(parents=True, exist_ok=True)
    sf.write(d / f"{name}_{tag}.wav", x, sr)

if name == "supertonic":
    from supertonic import TTS
    m = TTS(model_dir=root / "models/supertonic-3", auto_download=False, intra_op_num_threads=2, inter_op_num_threads=1)
    F = m.get_voice_style("F1")
    def say(t, seed=1, style=F, **k):
        np.random.seed(seed); return m.synthesize(t, voice_style=style, lang="id", **k)[0].squeeze()
    sr = m.sample_rate
    for t in ("<laugh>", "<sigh>", "<breath>"): show(t.strip("<>"), say(f"{t} {T[9]}"), sr)
    show("tanpa_tag", say(T[9]), sr)
    show("speed0.85", say(T[9], speed=.85), sr)
    for v in ("F2", "F3", "M1", "M2"): show(v, say(T[0], style=m.get_voice_style(v)), sr)
else:
    import torch; torch.set_num_threads(2)
    from pocket_tts import TTSModel
    m = TTSModel.load_model(config=str(root / "models/pocket/indonesian_6l.yaml"), eos_threshold=-6.0)
    sr = m.sample_rate; V = sorted((root / "models/pocket/voices").glob("*.mp3"))
    st0 = m.get_state_for_audio_prompt(V[0])
    def say(t, seed=1, s=st0):
        torch.manual_seed(seed); return m.generate_audio(s, t).numpy().squeeze()
    for i in (1, 2, 3): show(f"suara{i+1}", say(T[0], s=m.get_state_for_audio_prompt(V[i])), sr)
for s in range(1, 5): show(f"tanya_seed{s}", say(T[0], s), sr)
for s in range(1, 4): show(f"sedih_seed{s}", say(T[5], s), sr)

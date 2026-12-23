"""Ukur satu model: taskset -c A,B python eval/bench.py {supertonic|pocket} [ulangan]
Env: STEPS (langkah Supertonic, default 8), LIMIT (jumlah kalimat)."""
import json, os, statistics as st, sys, time
from pathlib import Path

os.environ["OMP_NUM_THREADS"] = "2"
import numpy as np, soundfile as sf

name, reps = sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 2
root = Path(__file__).resolve().parent.parent
lines = (root / "eval/m0.txt").read_text().splitlines()[: int(os.getenv("LIMIT", "99"))]
steps = int(os.getenv("STEPS", "8"))
assert len(os.sched_getaffinity(0)) == 2, "jalankan lewat taskset dengan 2 core"

t = time.perf_counter()
if name == "supertonic":
    from supertonic import TTS
    m = TTS(model_dir=root / "models/supertonic-3", auto_download=False,
            intra_op_num_threads=2, inter_op_num_threads=1)
    style, sr = m.get_voice_style("F1"), m.sample_rate
    def say(text, seed):
        np.random.seed(seed)
        return m.synthesize(text, voice_style=style, lang="id", total_steps=steps)[0].squeeze()
else:
    import torch
    from pocket_tts import TTSModel
    torch.set_num_threads(2)
    m = TTSModel.load_model(config=str(root / "models/pocket/indonesian_6l.yaml"), eos_threshold=-6.0)
    voice = sorted((root / "models/pocket/voices").glob("*.mp3"))[0]
    state, sr = m.get_state_for_audio_prompt(voice), m.sample_rate
    def say(text, seed):
        torch.manual_seed(seed)
        return m.generate_audio(state, text).numpy().squeeze()
load = time.perf_counter() - t

say(lines[0], 0)  # pemanasan
out = root / "out/m0" / (f"{name}-{steps}" if name == "supertonic" else name)
out.mkdir(parents=True, exist_ok=True)
rows = []
for seed in range(1, reps + 1):
    for i, text in enumerate(lines):
        t = time.perf_counter()
        wav = say(text, seed)
        dt = time.perf_counter() - t
        rows.append((dt / (len(wav) / sr), len(wav) / sr, dt))
        sf.write(out / f"{i:02d}_s{seed}.wav", wav, sr)
rtf = [r[0] for r in rows]
print(json.dumps({"model": name, "steps": steps if name == "supertonic" else None, "core": sorted(os.sched_getaffinity(0)), "load_s": round(load, 2),
    "rtf_median": round(st.median(rtf), 3), "rtf_max": round(max(rtf), 3),
    "audio_s": round(sum(r[1] for r in rows), 1), "proc_s": round(sum(r[2] for r in rows), 1),
    "hwm_mb": int(next(l.split()[1] for l in open("/proc/self/status") if l.startswith("VmHWM"))) // 1024}))

"""WER dalang (mesin + normalisasi, tanpa juri) pada 100 kalimat Indonesia MiniMax TTS-Multilingual-Test-Set.
  curl -L --create-dirs -o out/wer/indonesian.txt \\
    https://huggingface.co/datasets/MiniMaxAI/TTS-Multilingual-Test-Set/resolve/main/text/indonesian.txt
  python eval/wer_minimax.py i               bagian i dari 4 (jalankan bersamaan: taskset -c i,i+4)
  python eval/wer_minimax.py rangkum [file]  WER dari hasil"""
import json, re, sys
from pathlib import Path

out = Path(__file__).resolve().parent.parent / "out/wer"

if len(sys.argv) < 2:
    sys.exit(__doc__)
if sys.argv[1] == "rangkum":
    files = [Path(sys.argv[2])] if len(sys.argv) > 2 else sorted(out.glob("bagian*.json"))
    rows = [r for f in files for r in json.loads(f.read_text())]
    for nama in ("semua", "F1", "M3"):
        v = [r for r in rows if nama in ("semua", r["suara"])]
        print(f"{nama}: {len(v)} kalimat, WER {100 * sum(r['salah'] / r['kata'] for r in v) / len(v):.2f}%, sempurna {sum(not r['salah'] for r in v)}")
    sys.exit()

import numpy as np, soundfile as sf
from faster_whisper import WhisperModel
from dalang.engine import Supertonic
from dalang.judge import SECOND_DIR, to16k
from dalang.normalize import normalize

words = lambda t: re.sub(r"[^\w\s]", "", normalize(t).lower()).split()


def edits(a, b):
    r = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        p, r[0] = r[0], i
        for j, y in enumerate(b, 1):
            p, r[j] = r[j], min(r[j] + 1, r[j - 1] + 1, p + (x != y))
    return r[-1]


part = int(sys.argv[1])
np.random.seed(part)
engine, hasil = Supertonic(), []
stt = WhisperModel(str(SECOND_DIR), device="cpu", compute_type="int8", cpu_threads=2)
rows = [l.split("|", 1) for l in (out / "indonesian.txt").read_text().splitlines() if "|" in l]
for i, (who, text) in list(enumerate(rows))[part::4]:
    suara, f = "M3" if who.endswith("_male") else "F1", out / f"{i:03d}.wav"
    if not f.exists():
        sf.write(f, engine.synthesize(normalize(text), suara, 1.05), engine.sample_rate)
    x, sr = sf.read(f)
    heard = " ".join(s.text.strip() for s in stt.transcribe(to16k(x, sr), language="id", beam_size=5,
                                                            condition_on_previous_text=False)[0])
    a, b = words(text), words(heard)
    hasil.append({"i": i, "suara": suara, "salah": edits(a, b), "kata": len(a), "detik": round(len(x) / sr, 2), "terdengar": heard})
(out / f"bagian{part}.json").write_text(json.dumps(hasil, ensure_ascii=False))

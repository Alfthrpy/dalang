"""Varian pengaturan Whisper base: taskset -c A,B python eval/stt_varian.py '<json kwargs transcribe>'"""
import json, statistics as st, sys, time
from pathlib import Path
import soundfile as sf
from faster_whisper import WhisperModel
from dalang.judge import cer, to16k

root = Path(__file__).resolve().parent.parent
extra = json.loads(sys.argv[1])
items = [(root / "models/kalibrasi" / r["file"], r["text"])
         for r in json.loads((root / "models/kalibrasi/teks.json").read_text())]
items += [(root / f"out/m0/supertonic-8/{i:02d}_s1.wav", t)
          for i, t in enumerate((root / "eval/m0.txt").read_text().splitlines())]
m = WhisperModel(str(root / "models/whisper-base"), device="cpu", compute_type="int8", cpu_threads=2)
scores, secs = [], []
for path, text in items:
    audio = to16k(*sf.read(path, dtype="float32"))
    if "chunk_length" in extra and len(audio) / 16000 > extra["chunk_length"] - 1:
        continue  # klip lebih panjang dari jendela
    t = time.perf_counter()
    segments, _ = m.transcribe(audio, language="id", beam_size=1, temperature=0,
                               condition_on_previous_text=False, without_timestamps=True, **extra)
    heard = " ".join(s.text.strip() for s in segments)
    secs.append(time.perf_counter() - t)
    scores.append((cer(text, heard), path.parent.name != "kalibrasi"))
for name, tts in (("manusia", False), ("supertonic", True)):
    v = sorted(s for s, is_tts in scores if is_tts == tts)
    print(extra, name, "n", len(v), "median", round(st.median(v), 3), "p90", round(v[int(.9 * (len(v) - 1))], 3), "max", round(v[-1], 3), "gagal>0.2:", sum(s > .2 for s in v))
print(extra, "detik/klip", round(st.median(secs), 2))

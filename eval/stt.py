"""CER dan waktu per klip satu model Whisper: taskset -c A,B python eval/stt.py {tiny|base|small}"""
import json, statistics as st, sys, time
from pathlib import Path
import soundfile as sf
from faster_whisper import WhisperModel
from dalang.judge import cer, to16k

root = Path(__file__).resolve().parent.parent
size = sys.argv[1]
human = [(root / "models/kalibrasi" / r["file"], r["text"])
         for r in json.loads((root / "models/kalibrasi/teks.json").read_text())]
tts = [(root / f"out/m0/supertonic-8/{i:02d}_s1.wav", t)
       for i, t in enumerate((root / "eval/m0.txt").read_text().splitlines())]
m = WhisperModel(str(root / f"models/whisper-{size}"), device="cpu", compute_type="int8", cpu_threads=2)

def hear(path):
    segments, _ = m.transcribe(to16k(*sf.read(path, dtype="float32")), language="id", beam_size=1, temperature=0,
                               condition_on_previous_text=False, without_timestamps=True)
    return " ".join(s.text.strip() for s in segments)

hear(tts[0][0])  # pemanasan
report = {"model": size}
for name, items in (("manusia", human), ("supertonic", tts)):
    scores, seconds, detail = [], [], []
    for path, text in items:
        t = time.perf_counter(); heard = hear(path); seconds.append(time.perf_counter() - t)
        scores.append(cer(text, heard)); detail.append({"file": path.name, "cer": round(scores[-1], 3), "teks": text, "dengar": heard})
    report[name] = {"n": len(items), "cer_median": round(st.median(scores), 3), "cer_mean": round(st.mean(scores), 3),
                    "cer_p90": round(sorted(scores)[int(.9 * (len(scores) - 1))], 3), "cer_max": round(max(scores), 3),
                    "detik_per_klip": round(st.median(seconds), 2)}
    (root / f"out/stt-{size}-{name}.json").write_text(json.dumps(detail, ensure_ascii=False, indent=1))
info = [sf.info(str(p)).duration for p, _ in human + tts]
report["durasi_klip_median"] = round(st.median(info), 1)
report["ram_mb"] = int(next(l.split()[1] for l in open("/proc/self/status") if l.startswith("VmHWM"))) // 1024
print(json.dumps(report))

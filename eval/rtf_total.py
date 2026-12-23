"""RTF dari ujung ke ujung (normalisasi, sintesis, juri, sambung): taskset -c A,B python eval/rtf_total.py"""
import os, tempfile, time
from pathlib import Path
from dalang.engine import Supertonic
from dalang.judge import Judge
from dalang.render import render
from dalang.script import Line, check

root = Path(__file__).resolve().parent.parent
engine, judge = Supertonic(), Judge()
spoken, _ = check([Line(text=t) for t in (root / "eval/m0.txt").read_text().splitlines()], "default", list(engine.voices()))
with tempfile.TemporaryDirectory() as tmp:
    render(engine, spoken[:1], "F1", Path(tmp), judge, 1)  # pemanasan
    for name, j in (("tanpa juri", None), ("dengan juri", judge)):
        t = time.perf_counter()
        r = render(engine, spoken, "F1", Path(tmp), j, 1)
        d = time.perf_counter() - t
        print(f"langkah={engine.steps} {name}: {d:.1f} dtk / {r['duration_ms']/1000:.1f} dtk audio, RTF {d/(r['duration_ms']/1000):.2f}, periksa {sum(x['status']!='ok' for x in r['lines'])}")
print("RAM puncak MB", int(next(l.split()[1] for l in open("/proc/self/status") if l.startswith("VmHWM"))) // 1024)

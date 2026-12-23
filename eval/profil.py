"""Waktu per tahap untuk naskah berperan: taskset -c A,B python eval/profil.py"""
import tempfile, time
from collections import defaultdict
from pathlib import Path
import numpy as np
from dalang import render as R
from dalang.engine import Supertonic
from dalang.judge import Judge
from dalang.script import Line, check

L = [("Malam itu, angin bertiup kencang di tepi hutan.", "F1", "netral", ["kencang"]),
     ('"Kakek, suara apa itu?"', "M1", "takut", []), ("bisiknya.", "F1", "netral", []),
     ('"Tenang, Nak.', "M2", "tenang", []), ('Itu cuma burung hantu,"', "M2", "tenang", []), ("jawab Kakek.", "F1", "netral", []),
     ("Tiba-tiba semak di depan mereka bergerak.", "F1", "takut", ["bergerak"]),
     ('"Kakek, lari!"', "M1", "panik", []), ("teriak Raka.", "F1", "takut", [])]
e, j = Supertonic(), Judge()
spent, calls = defaultdict(float), defaultdict(int)

def timed(name, f):
    def g(*a, **k):
        t = time.perf_counter(); out = f(*a, **k); spent[name] += time.perf_counter() - t; calls[name] += 1
        return out
    return g

e.synthesize = timed("sintesis", e.synthesize)
R.shape = timed("dsp", R.shape)
one = j.transcribe_all
def heard(clips, model_dir):
    return timed(model_dir.name, one)(clips, model_dir)
j.transcribe_all = heard
spoken, _ = check([Line(text=a, voice=b, emotion=c, emphasis=d) for a, b, c, d in L], "F1", list(e.voices()))
e.sample_rate
t = time.perf_counter()
with tempfile.TemporaryDirectory() as tmp:
    r = R.render(e, spoken, "F1", Path(tmp), j, 3)
total = time.perf_counter() - t
print(f"total {total:.1f} dtk untuk {r['duration_ms']/1000:.1f} dtk audio, {len(spoken)} potongan")
for k in spent: print(f"  {k:16} {spent[k]:6.1f} dtk  {calls[k]}x")
print([x["index"] for x in r["lines"] if x["status"] != "ok"], "periksa")

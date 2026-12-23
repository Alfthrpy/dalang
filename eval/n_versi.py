"""Nilai 2 versi tiap kalimat eval/final.txt. Jalankan 4 bagian: taskset -c i,i+4 python eval/n_versi.py i
lalu rangkum: python eval/n_versi.py rangkum"""
import json, sys, time
from pathlib import Path
import numpy as np, soundfile as sf

root = Path(__file__).resolve().parent.parent
out = root / "out/n_versi"; out.mkdir(parents=True, exist_ok=True)

if sys.argv[1] == "rangkum":
    rows = [r for f in sorted(out.glob("bagian*.json")) for r in json.loads(f.read_text())]
    bad = lambda v: bool(v["problems"])
    v1 = [r for r in rows if bad(r["v"][0])]
    print("kalimat", len(rows), "| v1 gagal", len(v1), "| v2 gagal", sum(bad(r["v"][1]) for r in rows),
          "| v1 gagal tapi v2 lolos", sum(not bad(r["v"][1]) for r in v1))
    cers = np.array([[v["cer"] for v in r["v"]] for r in rows])
    print("CER rata-rata v1", round(cers[:, 0].mean(), 4), "| pilih terbaik dari 2", round(cers.min(1).mean(), 4),
          "| median selisih antar-versi", round(float(np.median(abs(cers[:, 0] - cers[:, 1]))), 4))
    for r in rows:
        if bad(r["v"][0]) or bad(r["v"][1]):
            print(r["i"], r["text"], "|", " || ".join("; ".join(v["problems"]) or "lolos" for v in r["v"]))
    sys.exit()

from dalang.engine import Supertonic
from dalang.judge import Judge, cer
from dalang.normalize import normalize

part = int(sys.argv[1])
engine, judge, rows = Supertonic(), Judge(), []
for i, text in list(enumerate((root / "eval/final.txt").read_text().splitlines()))[part::4]:
    versions = []
    for seed in (1, 2):
        np.random.seed(seed)
        spoken = normalize(text)
        x = engine.synthesize(spoken, "F1", 1.05)
        problems, score = judge.check(x, engine.sample_rate, [spoken, text])
        sf.write(out / f"{i:02d}_s{seed}.wav", x, engine.sample_rate)
        versions.append({"cer": score, "problems": problems})
    rows.append({"i": i, "text": text, "v": versions})
(out / f"bagian{part}.json").write_text(json.dumps(rows, ensure_ascii=False))

"""Contoh untuk dinilai telinga: python eval/contoh_m3.py"""
from pathlib import Path
import numpy as np, soundfile as sf
from dalang.engine import Supertonic
from dalang.judge import Judge
from dalang.render import render
from dalang.script import Line, check

root = Path(__file__).resolve().parent.parent
out = root / "out/kirim"
e, j = Supertonic(), Judge()

def make(name, lines):
    spoken, _ = check([Line(**x) for x in lines], "default", list(e.voices()))
    np.random.seed(3)
    r = render(e, spoken, "F1", root / "out/renders", j, 3)
    Path(r["audio"]).replace(out / name)
    print(name, r["duration_ms"] / 1000, "dtk", [(x["index"], x["status"], x.get("notes")) for x in r["lines"] if x["status"] != "ok" or "notes" in x])

# enam gaya: kalimat netral dulu, lalu bergaya
S = "Aku tidak menyangka dia akan datang malam ini."
make("4-enam-emosi.wav", [x for emo in ("senang", "sedih", "marah", "takut", "tenang", "panik")
     for x in ({"text": f"Ini {emo}.", "pause_after_ms": 500}, {"text": S, "voice": "F2", "emotion": emo, "pause_after_ms": 1200})])
# penekanan: kalimat sama, kata tekanan berbeda
K = "Bukan aku yang mengambil uang itu kemarin."
make("5-tebak-penekanan.wav", [{"text": K, "emphasis": [w], "pause_after_ms": 1500} for w in ("uang", "aku", "kemarin", "mengambil")])

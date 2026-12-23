"""Ejaan singkatan mana yang terdengar benar? (tiket 017)
  python eval/singkatan.py i        bagian i dari 4 (jalankan bersamaan, DALANG_THREADS=1)
  python eval/singkatan.py rangkum  jumlah singkatan yang terdengar utuh per ejaan
Pendengarnya Whisper small, satu klip sekali dengar. Ia mengenal singkatan umum, jadi bisa menolong ucapan yang kabur."""
import json, re, sys
from collections import Counter
from pathlib import Path

out = Path(__file__).resolve().parent.parent / "out/singkatan"
HURUF = dict(zip("ABCDEFGHIJKLMNOPQRSTUVWXYZ",
                 "a be ce de e ef ge ha i je ka el em en o pe ki er es te u fe we eks ye zet".split()))
AKSEN = HURUF | dict(zip("BCDEGPTVW", "bé cé dé é gé pé té fé wé".split()))
EJAAN = {"polos": lambda s: s,
         "spasi": lambda s: " ".join(HURUF[c] for c in s),
         "aksen": lambda s: " ".join(AKSEN[c] for c in s)}


def bunyi(t):
    """Singkatan (huruf besar, atau tanpa vokal) menjadi nama hurufnya, supaya "KTP" sama dengan "ka tepe"."""
    t = re.sub(r"[A-Z]{2,}|\b[A-Z]\b|\b[b-df-hj-np-tv-zB-DF-HJ-NP-TV-Z]{2,5}\b",
               lambda m: "".join(HURUF[c] for c in m[0].upper()), t)
    return re.sub(r"[^a-z]", "", t.lower()).replace("v", "f")


UJI = "NIB PPh KTP PLN BRI UGM TNI SMK PDF DKI BBM KRL".upper().split()
SUARA, KALIMAT = ("F1", "F5", "M1", "M4"), "Kemarin saya bertanya soal {} kepada ibu."

if sys.argv[1:] == ["rangkum"]:
    rows = [r | {"benar": f"soal{bunyi(r['singkatan'])}k" in bunyi(r["terdengar"])} for f in sorted(out.glob("bagian*.json")) for r in json.loads(f.read_text())]
    for ejaan in EJAAN:
        v = [r for r in rows if r["ejaan"] == ejaan]
        benar = Counter(r["singkatan"] for r in v if r["benar"])
        print(f"{ejaan}: {sum(benar.values())}/{len(v)}", {s: benar[s] for s in UJI})
        print("   salah:", [f"{r['singkatan']}/{r['suara']}: {r['terdengar'][20:50]}" for r in v if not r["benar"]][:8])
    sys.exit()

import numpy as np
from faster_whisper import WhisperModel
from dalang.engine import Supertonic
from dalang.judge import SECOND_DIR, to16k

part = int(sys.argv[1])
np.random.seed(part)
engine, rows = Supertonic(), []
stt = WhisperModel(str(SECOND_DIR), device="cpu", compute_type="int8", cpu_threads=1)
for ejaan, singkatan, suara in [(e, s, v) for s in UJI for v in SUARA for e in EJAAN][part::4]:
    x = engine.synthesize(KALIMAT.format(EJAAN[ejaan](singkatan)), suara, 1.05)
    segments, _ = stt.transcribe(to16k(x, engine.sample_rate), language="id", beam_size=5)
    heard = " ".join(s.text.strip() for s in segments)
    rows.append({"ejaan": ejaan, "singkatan": singkatan, "suara": suara, "terdengar": heard})
out.mkdir(parents=True, exist_ok=True)
(out / f"bagian{part}.json").write_text(json.dumps(rows, ensure_ascii=False))

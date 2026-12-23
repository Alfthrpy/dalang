"""Normalisasi lama lawan baru untuk singkatan, di kalimat wajar (tiket 017).
  python eval/singkatan_akhir.py i        bagian i dari 4 (jalankan bersamaan, DALANG_THREADS=1)
  python eval/singkatan_akhir.py rangkum"""
import json, sys
from collections import Counter
from pathlib import Path

out = Path(__file__).resolve().parent.parent / "out/singkatan"
KALIMAT = [("NPWP", "Syarat pinjaman ini cuma NPWP dan surat usaha."), ("NPWP", "Adik saya baru saja membuat NPWP kemarin."),
           ("NIB", "Warung itu sekarang punya NIB sendiri."), ("NIB", "Tanpa NIB usahanya belum terdaftar."),
           ("UMKM", "Pelatihan UMKM dibuka besok siang."), ("BPJS", "Antrean BPJS panjang sekali hari ini.")]

if sys.argv[1:] == ["rangkum"]:
    rows = [r for f in sorted(out.glob("akhir*.json")) for r in json.loads(f.read_text())]
    for versi in ("lama", "baru"):
        v = [r for r in rows if r["versi"] == versi]
        print(f"{versi}: {sum(r['benar'] for r in v)}/{len(v)}", dict(Counter(r["singkatan"] for r in v if r["benar"])))
        print("   salah:", [f"{r['suara']}: {r['terdengar']}" for r in v if not r["benar"]])
    sys.exit()

import numpy as np
from faster_whisper import WhisperModel
from dalang.engine import Supertonic
from dalang.judge import SECOND_DIR, canonical, to16k
from dalang.normalize import normalize

part = int(sys.argv[1])
np.random.seed(50 + part)
engine, rows = Supertonic(), []
stt = WhisperModel(str(SECOND_DIR), device="cpu", compute_type="int8", cpu_threads=1)
for versi, singkatan, text, suara in [(m, s, t, v) for s, t in KALIMAT for v in ("F1", "F5", "M1", "M4")
                                      for m in ("lama", "baru")][part::4]:
    # say_as ke dirinya sendiri = singkatan dibiarkan, seperti sebelum tiket 017
    said = normalize(text, {singkatan: singkatan} if versi == "lama" else None)
    x = engine.synthesize(said, suara, 1.05)
    heard = " ".join(s.text.strip() for s in stt.transcribe(to16k(x, engine.sample_rate), language="id", beam_size=5)[0])
    rows.append({"versi": versi, "singkatan": singkatan, "suara": suara,
                 "benar": canonical(singkatan) in canonical(heard), "terdengar": heard})
out.mkdir(parents=True, exist_ok=True)
(out / f"akhir{part}.json").write_text(json.dumps(rows, ensure_ascii=False))

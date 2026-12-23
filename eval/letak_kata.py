"""Seberapa tepat Whisper menemukan letak kata? Kata disintesis satu-satu lalu disambung,
sehingga batas aslinya diketahui: python eval/letak_kata.py {base|small}"""
import sys
from pathlib import Path
import numpy as np
from faster_whisper import WhisperModel
from dalang.engine import Supertonic
from dalang.judge import canonical, to16k
from dalang.render import polish

root = Path(__file__).resolve().parent.parent
e = Supertonic(); sr = e.sample_rate
m = WhisperModel(str(root / f"models/whisper-{sys.argv[1]}"), device="cpu", compute_type="int8", cpu_threads=2)
errors, found, total, iou, start_err, end_err = [], 0, 0, [], [], []
UJI = ["ayah bekerja di bengkel dekat pelabuhan", "tolong ambilkan kacamata di atas meja", "raja tua itu memandang putrinya",
       "lampu lantai dua tiba tiba padam", "kami makan bersama di bawah pohon", "dia berlari menuju jembatan kayu"]
SHIFT = (float(sys.argv[2]), float(sys.argv[3])) if len(sys.argv) > 2 else (0.0, 0.0)
for n, text in enumerate(UJI if "uji" in sys.argv else ["bukan aku yang mengambil uangnya", "kamu harus pulang sekarang juga", "dia membeli rumah di tepi sungai",
                          "besok kita berangkat pagi sekali", "kakek menunggu di depan pintu", "semua orang sudah tahu rahasia itu"]):
    audio, truth, t = [], [], 0.0
    for k, w in enumerate(text.split()):
        np.random.seed(n * 10 + k)
        x = polish(e.synthesize(w, "F1", 1.05), sr)
        loud = np.flatnonzero(np.abs(x) > .01)   # batas bunyi, tanpa senyap tepi
        truth.append((w, t + loud[0] / sr, t + loud[-1] / sr)); audio += [x, np.zeros(int(.04 * sr), np.float32)]; t += len(x) / sr + .04
    seg, _ = m.transcribe(to16k(np.concatenate(audio), sr), language="id", beam_size=1, temperature=0,
                          condition_on_previous_text=False, word_timestamps=True)
    heard = [(canonical(w.word), w.start + SHIFT[0], w.end + SHIFT[1]) for s in seg for w in s.words]
    for w, a, b in truth:
        total += 1
        hit = [h for h in heard if h[0] == w]
        if hit:
            found += 1
            h = min(hit, key=lambda h: abs(h[1] - a))
            start_err.append(h[1] - a); end_err.append(h[2] - b)
            iou.append(max(0, min(b, h[2]) - max(a, h[1])) / (max(b, h[2]) - min(a, h[1])))
print(sys.argv[1], f"kata ditemukan {found}/{total} | tumpang tindih median {np.median(iou):.2f}, di bawah 0,5: {sum(v < .5 for v in iou)} | "
      f"geser awal median {np.median(start_err):+.2f} dtk, akhir {np.median(end_err):+.2f} dtk | |awal| {np.median(np.abs(start_err)):.2f}, |akhir| {np.median(np.abs(end_err)):.2f}")

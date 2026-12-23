"""Dengarkan potongan satu per satu lawan digabung dalam satu jendela: python eval/juri_gabung.py"""
import time
import numpy as np
from faster_whisper import WhisperModel
from dalang.engine import Supertonic
from dalang.judge import cer, to16k
from dalang.normalize import normalize
from dalang.render import polish

SETS = [[("Malam itu, angin bertiup kencang di tepi hutan.", "F1"), ('"Kakek, suara apa itu?"', "M1"), ("bisiknya.", "F1"),
         ('"Tenang, Nak.', "M2"), ('Itu cuma burung hantu,"', "M2"), ("jawab Kakek.", "F1"),
         ("Tiba-tiba semak di depan mereka bergerak.", "F1"), ('"Kakek, lari!"', "M1"), ("teriak Raka.", "F1")],
        [("Pagi itu kabut masih menutupi desa.", "F1"), ("Ya sudah.", "M2"), ("kata Ibu.", "F1"), ("Jangan pergi!", "F2"),
         ("Siapa di sana?", "M3"), ("Lampunya tiba-tiba padam.", "F1"), ("Aku takut.", "F2"), ("Tidak apa-apa, Nak.", "M2")]]
e = Supertonic(); sr = e.sample_rate
m = WhisperModel("models/whisper-base", device="cpu", compute_type="int8", cpu_threads=2)
KW = dict(language="id", beam_size=1, temperature=0, condition_on_previous_text=False, no_repeat_ngram_size=4)
for n, items in enumerate(SETS):
    clips = []
    for i, (t, v) in enumerate(items):
        np.random.seed(i); clips.append(to16k(polish(e.synthesize(normalize(t), v, 1.05), sr), sr))
    t0 = time.perf_counter()
    single = [" ".join(s.text.strip() for s in m.transcribe(c, without_timestamps=True, **KW)[0]) for c in clips]
    a = time.perf_counter() - t0
    gap = np.zeros(int(.8 * 16000), np.float32)
    bounds, t = [], 0.0
    for c in clips:
        bounds.append((t, t + len(c) / 16000)); t += (len(c) + len(gap)) / 16000
    joined = np.concatenate([x for c in clips for x in (c, gap)])
    t0 = time.perf_counter()
    words = [w for s in m.transcribe(joined, word_timestamps=True, **KW)[0] for w in s.words]
    b = time.perf_counter() - t0
    group = [[] for _ in clips]
    for w in words:
        mid = (w.start + w.end) / 2
        group[min(range(len(clips)), key=lambda i: max(bounds[i][0] - mid, mid - bounds[i][1], 0))].append(w.word.strip())
    both = [(cer(t, s), cer(t, " ".join(g))) for (t, _), s, g in zip(items, single, group)]
    print(f"set {n}: {len(clips)} potongan, {t:.1f} dtk | satuan {a:.1f} dtk, dituduh {sum(x > .2 for x, _ in both)} | gabung {b:.1f} dtk, dituduh {sum(y > .2 for _, y in both)}")
    for (t, _), g, (x, y) in zip(items, group, both):
        if x > .2 or y > .2: print(f"   {t[:30]:30} satuan {x:.2f} | gabung {y:.2f} '{' '.join(g)[:40]}'")

"""Pindahkan nada, tempo, jeda, dan tenaga rekaman manusia ke suara Supertonic.

  python eval/contek.py rekaman.wav "teks yang diucapkan" [suara] [keluaran.wav]
Keluaran berisi tiga bagian berurutan: rekaman asli, TTS polos, TTS dengan intonasi contekan."""
import sys, warnings
from difflib import SequenceMatcher
from pathlib import Path
import numpy as np, soundfile as sf
warnings.simplefilter("ignore")
import pyworld as pw
from dalang.engine import Supertonic
from dalang.judge import Judge, canonical
from dalang.normalize import normalize
from dalang.render import polish

FRAME = 0.005


def envelope(x, sr, n):
    """Tenaga per frame 5 ms, dihaluskan 50 ms."""
    step = int(FRAME * sr)
    power = np.array([np.mean(x[i * step:(i + 1) * step] ** 2) if i * step < len(x) else 0 for i in range(n)])
    return np.sqrt(np.convolve(power, np.ones(10) / 10, mode="same"))


def edges(x, sr):
    loud = np.flatnonzero(np.abs(x) > 0.05 * np.abs(x).max())
    return loud[0] / sr, loud[-1] / sr


def anchors(tts_words, ref_words, tts_edges, ref_edges):
    """Titik-titik waktu yang berpadanan (TTS, rekaman), naik terus."""
    a = [canonical(w) for w, _, _ in tts_words]
    b = [canonical(w) for w, _, _ in ref_words]
    points = [(tts_edges[0], ref_edges[0])]
    matched = 0
    for block in SequenceMatcher(None, a, b, autojunk=False).get_matching_blocks():
        for k in range(block.size):
            matched += 1
            for edge in (1, 2):
                p = (tts_words[block.a + k][edge], ref_words[block.b + k][edge])
                if p[0] > points[-1][0] + 0.03 and p[1] > points[-1][1] + 0.03 and p[0] < tts_edges[1] and p[1] < ref_edges[1]:
                    points.append(p)
    points.append((tts_edges[1], ref_edges[1]))
    return np.array(points), matched, len(a)


def transfer(tts, sr, ref, ref_sr, points):
    f0, sp, ap = pw.wav2world(tts.astype(np.float64), sr)
    ref64 = ref.astype(np.float64)
    ref_f0, t_ref = pw.harvest(ref64, ref_sr, f0_floor=70, f0_ceil=500, frame_period=FRAME * 1000)
    start, end = points[0, 1], points[-1, 1]
    times = np.arange(start, end, FRAME)                    # garis waktu mengikuti manusia
    source = np.interp(times, points[:, 1], points[:, 0])   # frame TTS yang dipakai
    index = np.clip((source / FRAME).astype(int), 0, len(f0) - 1)

    voiced = ref_f0 > 0
    semitone = 12 * np.log2(ref_f0[voiced] / np.median(ref_f0[voiced]))
    contour = np.clip(np.interp(times, t_ref[voiced], semitone), -10, 12)
    out_f0 = np.where(f0[index] > 0, np.median(f0[f0 > 0]) * 2 ** (contour / 12), 0.0)

    ref_env = envelope(ref, ref_sr, len(t_ref))
    tts_env = envelope(tts, sr, len(f0))
    wanted = np.interp(times, t_ref, ref_env) / ref_env[voiced].mean()
    have = tts_env[index] / tts_env[f0 > 0].mean()
    gain = np.clip((wanted + 0.05) / (have + 0.05), 0.4, 2.0)

    y = pw.synthesize(out_f0, np.ascontiguousarray(sp[index]), np.ascontiguousarray(ap[index]), sr)
    y = y * np.interp(np.arange(len(y)) / sr, np.arange(len(gain)) * FRAME, gain)
    return y.astype(np.float32), out_f0, contour


if __name__ == "__main__":
    wav, text = sys.argv[1], sys.argv[2]
    voice = sys.argv[3] if len(sys.argv) > 3 else "F1"
    out = Path(sys.argv[4] if len(sys.argv) > 4 else "out/contek.wav")
    ref, ref_sr = sf.read(wav, dtype="float32")
    if ref.ndim > 1:
        ref = ref.mean(axis=1)
    engine, judge = Supertonic(), Judge()
    np.random.seed(1)
    tts = polish(engine.synthesize(normalize(text), voice, 1.05), engine.sample_rate)
    sr = engine.sample_rate
    tts_words, ref_words = judge.transcribe_all([(tts, sr)], judge.second_dir)[0], judge.transcribe_all([(ref, ref_sr)], judge.second_dir)[0]
    points, matched, total = anchors(tts_words, ref_words, edges(tts, sr), edges(ref, ref_sr))
    y, _, _ = transfer(tts, sr, ref, ref_sr, points)

    # cek: naik-turun nada hasil vs manusia pada waktu yang sama (hasil t = rekaman start + t)
    yf, yt = pw.harvest(y.astype(np.float64), sr, f0_floor=70, f0_ceil=500, frame_period=FRAME * 1000)
    hf, ht = pw.harvest(ref.astype(np.float64), ref_sr, f0_floor=70, f0_ceil=500, frame_period=FRAME * 1000)
    human_at = np.interp(yt + points[0, 1], ht, hf)
    both = (yf > 0) & (human_at > 70)
    fidelity = np.corrcoef(np.log(yf[both]), np.log(human_at[both]))[0, 1]

    human = polish(np.interp(np.arange(0, len(ref) / ref_sr, 1 / sr), np.arange(len(ref)) / ref_sr, ref).astype(np.float32), sr)
    y = polish(y, sr)
    gap = np.zeros(int(1.0 * sr), np.float32)
    out.parent.mkdir(parents=True, exist_ok=True)
    sf.write(out, np.concatenate([human, gap, tts, gap, y]), sr)
    print(f"kata sejajar {matched}/{total} | korelasi nada dengan manusia {fidelity:.2f}"
          f" | durasi manusia {len(human)/sr:.1f}, TTS {len(tts)/sr:.1f}, hasil {len(y)/sr:.1f} dtk -> {out}")

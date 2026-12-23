"""Buat audio per baris, rapikan, sambung, tulis WAV."""
import secrets
from pathlib import Path

import numpy as np
import soundfile as sf

from . import store
from .dsp import shape
from .normalize import normalize
from .script import Spoken

TARGET_RMS = 0.06


def polish(x: np.ndarray, sr: int) -> np.ndarray:
    """Buang senyap bawaan (jeda diatur kita), samakan kenyaringan, fade pendek."""
    active = np.flatnonzero(np.abs(x) > 0.01)
    if not active.size:
        raise RuntimeError("model menghasilkan audio senyap")
    x = x[max(0, active[0] - int(0.03 * sr)): active[-1] + int(0.08 * sr)].astype(np.float32)
    x = x * (TARGET_RMS / np.sqrt(np.mean(x**2)))
    x = x / max(1.0, float(np.abs(x).max()) / 0.98)
    n = min(int(0.01 * sr), len(x) // 2)
    ramp = np.linspace(0, 1, n, dtype=np.float32)
    x[:n] *= ramp
    x[len(x) - n:] *= ramp[::-1]
    return x


# Mengulang dengan seed lain tidak menolong (docs/hasil/M2-juri.md); tempo yang sedikit lebih lambat bisa.
RETRY_SPEED = (1.0, 0.85, 0.92)
SUGGESTION = "coba say_as, pace, atau suara lain; jangan ubah kata-kata naskah. Bisa jadi juri yang salah dengar"


def best_versions(engine, lines: list[Spoken], default_voice: str, judge, versions: int) -> list:
    """Sintesis semua potongan, poles, lalu nilai sekaligus; ulang hanya yang ditolak.

    Balikan per potongan: (audio, masalah, catatan), atau Exception bila sintesisnya gagal."""
    results, best = [None] * len(lines), {}
    pending = list(range(len(lines)))
    for attempt in range(max(1, versions)):
        clips, notes = {}, {}
        for n in pending:
            line = lines[n]
            voice = default_voice if line.voice == "default" else line.voice
            try:
                x = engine.synthesize(normalize(line.text, line.say_as), voice,
                                      line.speed * RETRY_SPEED[attempt % len(RETRY_SPEED)], line.emotion)
                # polesan akting mengatur tenaga sendiri, jadi kenyaringan disamakan sebelumnya
                clips[n] = polish(x, engine.sample_rate) if acted(line) else x
                notes[n] = []
            except Exception as error:  # satu baris gagal tidak membuang baris lain
                results[n] = error
        if not clips:
            break
        sr = engine.sample_rate
        stressed = [n for n in clips if lines[n].emphasis]
        spans = {}
        if stressed and judge is None:
            for n in stressed:
                notes[n].append("penekanan butuh model juri, tidak diterapkan")
        elif stressed:
            wanted = [(clips[n], sr, tuple(normalize(w, lines[n].say_as) for w in lines[n].emphasis)) for n in stressed]
            for n, (found, missing) in zip(stressed, judge.locate_all(wanted)):
                spans[n] = found
                notes[n] += [f"penekanan '{w}' tidak diterapkan: letak kata tidak ditemukan" for w in missing]
        clips = {n: shape(x, sr, lines[n].emotion, spans.get(n, ())) for n, x in clips.items()}
        if judge is None or versions == 0:
            verdicts = [([], 0.0)] * len(clips)
        else:
            verdicts = judge.check_all([(x, sr, [normalize(lines[n].text, lines[n].say_as), lines[n].text])
                                        for n, x in clips.items()])
        pending = []
        for (n, x), (problems, score) in zip(clips.items(), verdicts):
            if n not in best or (len(problems), score) < best[n][0]:
                best[n] = ((len(problems), score), x, problems, notes[n])
            if problems:
                pending.append(n)
        if not pending:
            break
    for n, (_, x, problems, note) in best.items():
        results[n] = (x if acted(lines[n]) else polish(x, engine.sample_rate), problems, note)
    return results


def acted(line: Spoken) -> bool:
    return line.emotion != "netral" or bool(line.emphasis)


def synthesize_lines(engine, lines: list[Spoken], default_voice: str, judge, versions: int):
    """Audio dan keterangan (baris asal, jeda) tiap potongan, plus laporan."""
    clips, meta, report = [], [], []
    for line, result in zip(lines, best_versions(engine, lines, default_voice, judge, versions)):
        i = line.index
        if isinstance(result, Exception):
            report.append({"index": i, "status": "gagal", "problem": str(result)})
            continue
        x, problems, notes = result
        clips.append(x)
        meta.append({"index": i, "pause_ms": line.pause_ms})
        report.append({"index": i, "status": "periksa", "problem": "; ".join(problems),
                       "suggestion": SUGGESTION} if problems else {"index": i, "status": "ok"})
        if notes:
            report[-1]["notes"] = notes

    # satu entri per baris naskah: status terburuk dari potongan-potongannya
    worst = {"ok": 0, "periksa": 1, "gagal": 2}
    merged = {}
    for entry in report:
        if worst[entry["status"]] >= worst[merged.get(entry["index"], {"status": "ok"})["status"]]:
            merged[entry["index"]] = entry
    if not clips:
        raise RuntimeError("Semua baris gagal: " + report[0]["problem"])
    return clips, meta, list(merged.values())


def join(clips: list[np.ndarray], meta: list[dict], sr: int, out_dir: Path) -> dict:
    parts = []
    for n, clip in enumerate(clips):
        if n:
            parts.append(np.zeros(int(meta[n - 1]["pause_ms"] / 1000 * sr), dtype=np.float32))
        parts.append(clip)
    audio = np.concatenate(parts)
    audio = audio / max(1.0, float(np.abs(audio).max()) / 0.98)  # gaya keras tidak boleh clipping
    out_dir.mkdir(parents=True, exist_ok=True)
    render_id = f"r_{secrets.token_hex(4)}"
    path = out_dir / f"{render_id}.wav"
    sf.write(path, audio, sr)
    return {"render_id": render_id, "audio": str(path.resolve()), "duration_ms": round(len(audio) / sr * 1000)}


def render(engine, lines: list[Spoken], default_voice: str, out_dir: Path,
           judge=None, versions: int = 3, script: dict | None = None) -> dict:
    """script (naskah mentah) disimpan bila diberikan, agar bisa direvisi per baris."""
    clips, meta, report = synthesize_lines(engine, lines, default_voice, judge, versions)
    result = join(clips, meta, engine.sample_rate, out_dir) | {"lines": report}
    if script is not None:
        store.save(out_dir, result["render_id"], script, clips, meta, engine.sample_rate)
    return result


def revise(engine, out_dir: Path, render_id: str, index: int, lines: list[Spoken], default_voice: str,
           script: dict, clips: list[np.ndarray], meta: list[dict], judge=None, versions: int = 3) -> dict:
    """Ganti potongan milik satu baris naskah; potongan lain dipakai apa adanya. Render lama tetap ada."""
    new_clips, new_meta, report = synthesize_lines(engine, lines, default_voice, judge, versions)
    at = [n for n, m in enumerate(meta) if m["index"] == index]
    start = at[0] if at else sum(m["index"] < index for m in meta)  # baris yang dulu gagal
    clips = clips[:start] + new_clips + clips[start + len(at):]
    meta = meta[:start] + new_meta + meta[start + len(at):]
    result = join(clips, meta, engine.sample_rate, out_dir) | {"lines": report}
    store.save(out_dir, result["render_id"], script, clips, meta, engine.sample_rate)
    return result

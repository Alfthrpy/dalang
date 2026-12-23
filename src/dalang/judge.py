"""Juri: menyaring versi yang salah ucap atau cacat. Tidak mengukur naturalness."""
import os
import re
import unicodedata
from difflib import SequenceMatcher
from pathlib import Path

import numpy as np

from .normalize import normalize


def canonical(text: str) -> str:
    """Hanya huruf dan angka, dengan angka dan singkatan dieja, agar ejaan yang berbeda tidak dihitung salah."""
    text = re.sub(r"<\w+>", "", text)
    # Whisper kadang menulis singkatan dengan huruf kecil ("npwp")
    text = re.sub(r"\b[b-df-hj-np-tv-z]{2,5}\b", lambda m: m[0].upper(), text, flags=re.I)
    plain = unicodedata.normalize("NFKD", normalize(text).lower())  # é -> e
    return re.sub(r"[^0-9a-z]", "", plain)


def cer(reference: str, heard: str) -> float:
    a, b = canonical(reference), canonical(heard)
    row = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        previous, row[0] = row[0], i
        for j, y in enumerate(b, 1):
            previous, row[j] = row[j], min(row[j] + 1, row[j - 1] + 1, previous + (x != y))
    return row[-1] / max(1, len(a))


def to16k(x: np.ndarray, sr: int) -> np.ndarray:
    """Resample lewat FFT (sekaligus low-pass) ke 16 kHz yang diminta Whisper."""
    n = round(len(x) * 16000 / sr)
    return (np.fft.irfft(np.fft.rfft(x)[: n // 2 + 1], n) * (n / len(x))).astype(np.float32)


def defects(x: np.ndarray, sr: int, text: str) -> list[str]:
    loud = np.flatnonzero(np.abs(x) > 0.01)
    if not loud.size:
        return ["senyap"]
    found = []
    if np.mean(np.abs(x) >= 0.999) > 0.001:
        found.append("clipping")
    if np.diff(loud).max(initial=0) > 1.5 * sr:
        found.append("jeda janggal di tengah kalimat")
    seconds, chars = (loud[-1] - loud[0]) / sr, len(canonical(text))
    if seconds < 0.03 * chars:
        found.append("terlalu pendek, kemungkinan terpotong")
    if seconds > 2 + 0.2 * chars:
        found.append("terlalu panjang untuk teksnya")
    return found


# Dikalibrasi di rekaman manusia (FLEURS) dan keluaran Supertonic; lihat docs/hasil/M2-juri.md
MAX_CER, MIN_EDITS = 0.2, 2
WINDOW, GAP = 28.0, 0.8  # detik
MODELS = Path(__file__).resolve().parents[2] / "models"
STT_DIR = Path(os.getenv("DALANG_STT_DIR", MODELS / "whisper-base"))
SECOND_DIR = Path(os.getenv("DALANG_STT2_DIR", MODELS / "whisper-small"))


class Judge:
    """Pendengar utama cepat; bila curiga, pendengar kedua yang lebih besar memastikan."""

    def __init__(self, model_dir: Path = STT_DIR, second_dir: Path = SECOND_DIR):
        self.model_dir, self.second_dir = model_dir, second_dir
        self._models = {}

    def available(self) -> bool:
        return (self.model_dir / "model.bin").is_file()

    def _model(self, model_dir: Path):
        if model_dir not in self._models:
            from faster_whisper import WhisperModel

            self._models[model_dir] = WhisperModel(str(model_dir), device="cpu", compute_type="int8",
                                                   cpu_threads=int(os.getenv("DALANG_THREADS", "2")))
        return self._models[model_dir]

    def transcribe_all(self, clips: list[tuple[np.ndarray, int]], model_dir: Path) -> list[list[tuple[str, float, float]]]:
        """Kata dan waktunya (relatif terhadap klip) untuk banyak klip sekaligus.

        Whisper selalu memproses jendela 30 detik, jadi klip pendek digabung: jauh lebih cepat,
        dan konteksnya mengurangi salah dengar (eval/juri_gabung.py)."""
        audio = [to16k(x, sr) for x, sr in clips]
        words = [[] for _ in audio]
        windows, size = [[]], 0
        for i, a in enumerate(audio):
            if windows[-1] and size + len(a) > WINDOW * 16000:
                windows.append([])
                size = 0
            windows[-1].append(i)
            size += len(a) + int(GAP * 16000)
        for window in filter(None, windows):
            parts, bounds, t = [], [], 0.0
            for i in window:
                parts += [audio[i], np.zeros(int(GAP * 16000), np.float32)]
                bounds.append((t, t + len(audio[i]) / 16000))
                t += len(audio[i]) / 16000 + GAP
            segments, _ = self._model(model_dir).transcribe(
                np.concatenate(parts), language="id", beam_size=1, temperature=0,
                condition_on_previous_text=False, word_timestamps=True, no_repeat_ngram_size=4)
            for w in (w for s in segments for w in s.words):
                middle = (w.start + w.end) / 2
                k = min(range(len(window)), key=lambda k: max(bounds[k][0] - middle, middle - bounds[k][1], 0))
                words[window[k]].append((w.word.strip(), w.start - bounds[k][0], w.end - bounds[k][0]))
        return words

    def locate_all(self, items: list[tuple[np.ndarray, int, tuple[str, ...]]]):
        """Per klip: rentang waktu tiap kata (akurasi: eval/letak_kata.py) dan kata yang tidak ketemu."""
        heard = self.transcribe_all([(x, sr) for x, sr, _ in items], self.model_dir)
        results = []
        for (_, _, wanted), words in zip(items, heard):
            spans, missing = [], []
            for word in wanted:
                want = canonical(word)
                score, start, end = max(((SequenceMatcher(None, want, canonical(h)).ratio(), a, b)
                                         for h, a, b in words), default=(0, 0, 0))
                if score >= 0.6:
                    spans.append((max(0.0, start), end))
                else:
                    missing.append(word)
            results.append((spans, missing))
        return results

    def check_all(self, items: list[tuple[np.ndarray, int, list[str]]]) -> list[tuple[list[str], float]]:
        """items: (audio, sr, ejaan yang sama-sama dianggap benar). Balikan: (masalah, CER)."""
        results = [(defects(x, sr, texts[0]), 1.0) for x, sr, texts in items]
        doubted = [i for i, (problems, _) in enumerate(results) if "senyap" not in problems]
        listeners = [self.model_dir] + ([self.second_dir] if (self.second_dir / "model.bin").is_file() else [])
        for n, model_dir in enumerate(listeners, 1):
            if not doubted:
                break
            heard = self.transcribe_all([items[i][:2] for i in doubted], model_dir)
            still = []
            for i, words in zip(doubted, heard):
                transcript = " ".join(w for w, _, _ in words)
                score, text = min((cer(t, transcript), t) for t in items[i][2])
                # kata pendek: satu-dua huruf sudah besar persentasenya
                wrong = score > MAX_CER and score * len(canonical(text)) > MIN_EDITS
                results[i] = (results[i][0], score)
                if wrong:
                    still.append(i)
                    if n == len(listeners):
                        results[i] = (results[i][0] + [f"terdengar '{transcript}'"], score)
            doubted = still
        return results

    def check(self, x: np.ndarray, sr: int, texts: list[str]) -> tuple[list[str], float]:
        return self.check_all([(x, sr, texts)])[0]

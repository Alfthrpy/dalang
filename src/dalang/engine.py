"""Model suara di balik satu antarmuka: voices(), synthesize(text, voice, speed), sample_rate."""
import os
from functools import cached_property
from pathlib import Path

import numpy as np

from .dsp import median_pitch, retune

# Nada median terukur (eval/suara.py); watak suara belum dinilai telinga.
VOICES = {
    "F1": "perempuan, nada sedang (~180 Hz); narator bawaan",
    "F2": "perempuan, nada tinggi (~195 Hz)",
    "F3": "perempuan, nada agak rendah (~170 Hz)",
    "F4": "perempuan, nada paling tinggi (~200 Hz)",
    "F5": "perempuan, nada rendah (~160 Hz)",
    "M1": "laki-laki, nada tinggi (~130 Hz)",
    "M2": "laki-laki, nada rendah (~90 Hz)",
    "M3": "laki-laki, nada agak rendah (~100 Hz)",
    "M4": "laki-laki, nada sedang (~120 Hz)",
    "M5": "laki-laki, nada paling rendah (~85 Hz)",
}
DEFAULT_VOICE = "F1"
MODEL_DIR = Path(os.getenv("DALANG_MODEL_DIR", Path(__file__).resolve().parents[2] / "models/supertonic-3"))

# Gaya "senang": campuran bobot F1..F5 dikurangi F1, dipakai setengah kekuatan pada suara mana pun.
# Dipilih pemilik dengan telinga (tiket 014, eval/jati_diri.py nomor 6): terdengar "semangat".
MIX = (0.38, 0.84, -0.82, 0.66, -0.06)
NETRAL = "Pagi itu ia berjalan pelan menuju pasar di ujung desa."


class Supertonic:
    def __init__(self, model_dir: Path = MODEL_DIR):
        self.model_dir = model_dir
        self.steps = int(os.getenv("DALANG_STEPS", "8"))

    def voices(self) -> dict[str, str]:
        return VOICES

    @cached_property
    def _tts(self):
        if not (self.model_dir / "onnx").is_dir():
            raise RuntimeError(
                f"Model tidak ditemukan di {self.model_dir}. Unduh: hf download supertone-oss-archive/supertonic-3 "
                f"--revision aafc6e32416a594460b32413efc49d7fe4ce6d46 --local-dir {self.model_dir}")
        from supertonic import TTS

        return TTS(model_dir=self.model_dir, auto_download=False,
                   intra_op_num_threads=int(os.getenv("DALANG_THREADS", "2")), inter_op_num_threads=1)

    @property
    def sample_rate(self) -> int:
        return self._tts.sample_rate

    def _run(self, text: str, style, speed: float) -> np.ndarray:
        return self._tts.synthesize(text, voice_style=style, lang="id", speed=speed, total_steps=self.steps)[0].squeeze()

    def _cheerful(self, voice: str):
        from supertonic import Style

        base = self._tts.get_voice_style(voice)
        women = [self._tts.get_voice_style(f"F{i}") for i in range(1, 6)]

        def moved(part):
            mix = sum(w * getattr(s, part) for w, s in zip(MIX, women))
            return (getattr(base, part) + 0.5 * (mix - getattr(women[0], part))).astype(np.float32)

        return Style(moved("ttl"), moved("dp"))

    @cached_property
    def _pitch(self) -> dict[str, float]:
        return {}

    def synthesize(self, text: str, voice: str, speed: float, emotion: str = "netral") -> np.ndarray:
        if emotion != "senang":
            return self._run(text, self._tts.get_voice_style(voice), speed)
        # gaya campuran ikut mengubah tinggi nada; dikembalikan supaya tetap terdengar orang yang sama
        if voice not in self._pitch:
            plain = self._run(NETRAL, self._tts.get_voice_style(voice), 1.05)
            self._pitch[voice] = median_pitch(plain, self.sample_rate)
        return retune(self._run(text, self._cheerful(voice), speed), self.sample_rate, self._pitch[voice])

"""Validasi naskah dari LLM: kesalahan berat menolak, kesalahan ringan jadi peringatan."""
import re
from dataclasses import dataclass

from pydantic import BaseModel, ConfigDict, Field

from .dsp import ALIAS, EMOTIONS

PACES = {"lambat": 0.9, "normal": 1.05, "cepat": 1.25}
MAX_LINES, MAX_CHARS, MAX_PAUSE_MS = 20, 300, 3000


class Line(BaseModel):
    model_config = ConfigDict(extra="allow")
    text: str = Field(description="Satu kalimat, maksimal 300 karakter")
    voice: str | None = Field(None, description="Suara untuk baris ini, misalnya tokoh cerita; lihat list_voices")
    pace: str | None = Field(None, description="lambat, normal, atau cepat")
    pause_after_ms: int | None = Field(None, description="Jeda sesudah baris, 0-3000; default dari tanda baca")
    say_as: dict[str, str] | None = Field(None, description='Ejaan ucap untuk nama atau istilah asing, {"file": "fail"}')
    emotion: str | None = Field(None, description="netral, takut, tenang, panik, senang, sedih, atau marah")
    emphasis: list[str] | None = Field(None, description="Maksimal 2 kata di text yang ditekankan")


@dataclass
class Spoken:
    text: str
    voice: str
    speed: float
    pause_ms: int
    say_as: dict[str, str]
    index: int = 0  # baris asal di naskah
    emotion: str = "netral"
    emphasis: tuple[str, ...] = ()


QUOTED = re.compile(r'"[^"]*"|“[^”]*”')


def split_dialogue(text: str, character: str, narrator: str) -> list[tuple[str, str]]:
    """'"Lari!" teriak Raka.' -> dialog dengan suara tokoh, keterangannya dengan suara narator."""
    parts, last = [], 0
    for m in QUOTED.finditer(text):
        parts += [(text[last:m.start()], narrator), (m[0], character)]
        last = m.end()
    parts = [(t.strip(), v) for t, v in parts + [(text[last:], narrator)] if re.search(r"\w", t)]
    return parts if len({v for _, v in parts}) > 1 else [(text, character)]


def default_pause(text: str) -> int:
    end = text.rstrip(" \"'”’)")
    if end.endswith(("...", "…")):
        return 700
    if end.endswith((".", "?", "!")):
        return 450
    return 250


def check(lines: list[Line], voice: str, voices: list[str]) -> tuple[list[Spoken], list[str]]:
    errors, warnings, out = [], [], []
    known = ", ".join(voices)
    if voice != "default" and voice not in voices:
        errors.append(f'voice: "{voice}" tidak ada. Pakai salah satu: {known}')
    if not 1 <= len(lines) <= MAX_LINES:
        errors.append(f"lines: berisi {len(lines)} baris. Kirim 1-{MAX_LINES} baris per panggilan")
    for i, line in enumerate(lines):
        at = f"lines[{i}]"
        text = line.text.strip()
        if not re.search(r"\w", text):
            errors.append(f"{at}.text: kosong. Isi dengan kalimat yang dibacakan")
        if len(text) > MAX_CHARS:
            errors.append(f"{at}.text: {len(text)} karakter. Pecah menjadi beberapa baris, maksimal {MAX_CHARS}")
        who = line.voice or voice
        if line.voice and line.voice not in voices and line.voice != "default":
            errors.append(f'{at}.voice: "{line.voice}" tidak ada. Pakai salah satu: {known}')
        if line.pace and line.pace not in PACES:
            warnings.append(f'{at}.pace: "{line.pace}" tidak dikenal, dipakai normal. Pilihan: {", ".join(PACES)}')
        pause = line.pause_after_ms
        if pause is None:
            pause = default_pause(text)
        elif not 0 <= pause <= MAX_PAUSE_MS:
            errors.append(f"{at}.pause_after_ms: {pause} di luar 0-{MAX_PAUSE_MS}")
        emotion = ALIAS.get(line.emotion, line.emotion) or "netral"
        if emotion not in EMOTIONS:
            warnings.append(f'{at}.emotion: "{line.emotion}" tidak dikenal, dipakai netral. Pilihan: {", ".join(EMOTIONS)}')
            emotion = "netral"
        for word in line.emphasis or []:
            if not re.search(rf"(?<!\w){re.escape(word)}(?!\w)", text, re.I):
                errors.append(f'{at}.emphasis: "{word}" tidak ada di text')
        if len(line.emphasis or []) > 2:
            errors.append(f"{at}.emphasis: maksimal 2 kata, kalau semua ditekankan tidak ada yang menonjol")
        if line.model_extra:
            warnings.append(f"{at}: field tidak dikenal diabaikan: {', '.join(line.model_extra)}")
        parts = split_dialogue(text, who, voice)
        for n, (part, speaker) in enumerate(parts, 1):
            acted = len(parts) == 1 or speaker == who  # keterangan narator tetap netral
            stressed = tuple(w for w in line.emphasis or [] if re.search(rf"(?<!\w){re.escape(w)}(?!\w)", part, re.I))
            out.append(Spoken(part, speaker, PACES.get(line.pace, PACES["normal"]),
                              pause if n == len(parts) else 200, line.say_as or {}, i,
                              emotion if acted else "netral", stressed))
    if errors:
        raise ValueError("Naskah ditolak, perbaiki lalu panggil lagi:\n- " + "\n- ".join(errors))
    return out, warnings

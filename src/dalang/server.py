"""Server MCP dalang (stdio)."""
import os
import threading
from pathlib import Path

from mcp.server.mcpserver import MCPServer
from mcp.server.mcpserver.exceptions import ToolError

from .dsp import EMOTIONS
from .engine import DEFAULT_VOICE, Supertonic
from .judge import Judge
from . import store
from .brief import Brief
from .render import render, revise
from .script import Line, check

INSTRUCTIONS = """dalang mengubah naskah menjadi suara bahasa Indonesia. Kamu sutradaranya.
Untuk naskah berdialog atau berperan: tanyakan dulu kebutuhan user (dipakai untuk apa, suasana, suara tokoh),
lalu catat dengan set_brief. speak menolak sebelum itu. Jangan bertanya ulang hal yang sudah dijelaskan.
Untuk teks panjang, buat contoh 2-3 baris dulu, minta komentar, baru lanjutkan.
Pecah naskah menjadi satu kalimat per baris. Dialog tokoh dipisah dari narasinya agar bisa berbeda suara.
Baris berstatus "periksa" mungkin salah ucap: perbaiki sesuai saran lalu kirim ulang baris itu.
Yang bisa diatur: voice, emotion, emphasis, pace, pause_after_ms, say_as.
emotion dan emphasis adalah olahan nada, tempo, dan tenaga, bukan akting penuh; jangan menjanjikan lebih.
emotion "senang" (atau "semangat") paling terasa: nadanya riang, jadi jangan dipakai untuk marah."""

server = MCPServer("dalang", instructions=INSTRUCTIONS)
engine = Supertonic()
brief = Brief()
judge = Judge()
VERSIONS = int(os.getenv("DALANG_VERSIONS", "3"))  # batas ulang; 0 = tanpa juri
OUT_DIR = Path(os.getenv("DALANG_OUT_DIR", Path(__file__).resolve().parents[2] / "out/renders"))
_lock = threading.Lock()  # satu render sekaligus, agar CPU tidak berebut


@server.tool()
def set_brief(user_answer: str, purpose: str | None = None, mood: str | None = None,
              characters: dict[str, str] | None = None) -> dict:
    """Catat kebutuhan user sebelum membacakan naskah berdialog. user_answer: kata-kata user sendiri
    (bukan tebakanmu); kosongkan untuk mendapat daftar pertanyaan. characters: nama tokoh -> suara,
    misalnya {"Raka": "M1"}; sesudah itu lines[].voice boleh diisi nama tokoh. Cukup sekali per sesi."""
    voices = list(engine.voices())
    wrong = [f'characters.{k}: "{v}" tidak ada. Pakai salah satu: {", ".join(voices)}'
             for k, v in (characters or {}).items() if v not in voices]
    if wrong:
        raise ToolError("\n".join(wrong))
    return brief.set(user_answer, purpose=purpose, mood=mood, characters=characters)


@server.tool()
def speak(lines: list[Line], voice: str = "default") -> dict:
    """Bacakan naskah menjadi satu file WAV. Hanya lines[].text yang wajib.
    voice adalah suara narator; lines[].voice mengganti suara per baris (untuk tokoh).
    lines[].emotion memberi gaya (takut, tenang, panik, senang, sedih, marah) dan lines[].emphasis menekankan
    maksimal 2 kata; pakai seperlunya, narasi biasanya netral.
    Maksimal 20 baris; teks panjang dikirim dalam beberapa panggilan.

    SEBELUM memanggil untuk naskah berdialog: tanyakan kebutuhan user lalu panggil set_brief.

    DILARANG mengubah, menambah, atau menghapus kata-kata naskah milik user, termasuk untuk memperbaiki
    baris "periksa". Yang boleh diubah: voice, pace, say_as, pemecahan baris. Bila tetap "periksa",
    biarkan dan beri tahu user baris mana."""
    narrator = DEFAULT_VOICE if voice == "default" else voice
    try:
        brief.require(lines, narrator)
        lines = [line.model_copy(update={"voice": brief.voice_of(line.voice)}) for line in lines]
        spoken, warnings = check(lines, voice, list(engine.voices()))
        use_judge = VERSIONS > 0 and judge.available()
        if VERSIONS > 0 and not use_judge:
            warnings.append(f"juri tidak aktif: model tidak ada di {judge.model_dir}")
        with _lock:
            script = {"voice": voice, "lines": [line.model_dump(exclude_none=True) for line in lines]}
            result = render(engine, spoken, narrator, OUT_DIR, judge if judge.available() else None, VERSIONS, script)
    except (ValueError, RuntimeError) as error:
        raise ToolError(str(error)) from error
    return result | ({"warnings": warnings} if warnings else {})


@server.tool()
def revise_line(render_id: str, index: int, changes: dict) -> dict:
    """Buat ulang SATU baris dari render sebelumnya. index mulai dari 0 sesuai urutan lines.
    changes hanya berisi field yang diubah, misalnya {"voice": "M3", "pace": "lambat"}.
    Isi null untuk mengembalikan field ke default. Jangan ubah text kecuali user memintanya.
    Hasilnya render_id baru; render lama tetap ada."""
    try:
        script, clips, meta, _ = store.load(OUT_DIR, render_id)
        if not 0 <= index < len(script["lines"]):
            raise ValueError(f"index {index} di luar jangkauan. Render ini punya baris 0-{len(script['lines']) - 1}")
        merged = {k: v for k, v in (script["lines"][index] | changes).items() if v is not None}
        if "text" not in merged:
            raise ValueError("changes.text: tidak boleh dikosongkan")
        script["lines"][index] = merged
        spoken, warnings = check([Line(**x) for x in script["lines"]], script["voice"], list(engine.voices()))
        narrator = DEFAULT_VOICE if script["voice"] == "default" else script["voice"]
        with _lock:
            result = revise(engine, OUT_DIR, render_id, index, [x for x in spoken if x.index == index], narrator,
                            script, clips, meta, judge if judge.available() else None, VERSIONS)
    except (ValueError, RuntimeError) as error:
        raise ToolError(str(error)) from error
    warnings = [w for w in warnings if w.startswith(f"lines[{index}]")]
    return result | ({"warnings": warnings} if warnings else {})


@server.tool()
def list_voices() -> dict:
    """Daftar suara yang tersedia beserta keterangannya."""
    return {"default": DEFAULT_VOICE, "emotions": list(EMOTIONS),
            "voices": [{"name": k, "description": v} for k, v in engine.voices().items()]}


def main():
    server.run("stdio")


if __name__ == "__main__":
    main()

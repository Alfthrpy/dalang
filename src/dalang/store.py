"""Simpan render (naskah + audio per baris) agar satu baris bisa dibuat ulang."""
import json
import re
from pathlib import Path

import numpy as np

KEEP = 30  # render terakhir yang disimpan


def save(out_dir: Path, render_id: str, script: dict, clips: list[np.ndarray], meta: list[dict], sr: int) -> None:
    np.savez(out_dir / f"{render_id}.npz", *clips)
    (out_dir / f"{render_id}.json").write_text(json.dumps({"script": script, "clips": meta, "sr": sr}, ensure_ascii=False))
    for old in sorted(out_dir.glob("r_*.json"), key=lambda p: p.stat().st_mtime_ns, reverse=True)[KEEP:]:
        for suffix in (".json", ".npz", ".wav"):
            old.with_suffix(suffix).unlink(missing_ok=True)


def load(out_dir: Path, render_id: str) -> tuple[dict, list[np.ndarray], list[dict], int]:
    path = out_dir / f"{render_id}.json"
    if not re.fullmatch(r"r_[0-9a-f]{8}", render_id) or not path.is_file():
        known = sorted(out_dir.glob("r_*.json"), key=lambda p: p.stat().st_mtime_ns, reverse=True)[:3]
        raise ValueError(f'render_id "{render_id}" tidak ada. Terbaru: {", ".join(p.stem for p in known) or "belum ada"}')
    data = json.loads(path.read_text())
    with np.load(path.with_suffix(".npz")) as z:
        clips = [z[f"arr_{i}"] for i in range(len(data["clips"]))]
    return data["script"], clips, data["clips"], data["sr"]

"""Angka uji buta di README harus tetap bisa dihitung dari bukti mentahnya."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "eval"))


def test_skor_readme_cocok_dengan_bukti():
    from dampak import skor

    text = skor(ROOT / "docs/hasil/bukti/uji-dampak")
    assert "64/64" in text
    assert "menang 14, seri 2, kalah 4 -> 75%" in text
    assert "menang 11, seri 0, kalah 9 -> 55%" in text
    assert "dalang 58%, polos 42%" in text

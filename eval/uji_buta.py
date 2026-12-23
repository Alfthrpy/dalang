"""Buat halaman uji buta A/B dari out/m0: python eval/uji_buta.py"""
import json, random, secrets
from pathlib import Path
import numpy as np, soundfile as sf
root = Path(__file__).resolve().parent.parent
src, dst = root / "out/m0", root / "out/uji-buta"; dst.mkdir(parents=True, exist_ok=True)
for f in dst.glob("*.wav"): f.unlink()
lines = (root / "eval/m0.txt").read_text().splitlines()
key, html = {}, []
# posisi seimbang (separuh A, separuh B) dan urutan soal diacak
order = random.sample(range(len(lines)), len(lines))
flip = [n % 2 == 0 for n in range(len(lines))]; random.shuffle(flip)
for i, (n, swap) in enumerate(zip(order, flip)):
    text = lines[n]
    pair = ["supertonic-8", "pocket"][::-1 if swap else 1]; cells = ""
    for side, model in zip("AB", pair):
        x, sr = sf.read(src / model / f"{n:02d}_s1.wav")
        x = x * 0.06 / np.sqrt((x ** 2).mean()); x = x / max(1, abs(x).max() / .98)
        fn = secrets.token_hex(4) + ".wav"; sf.write(dst / fn, x, sr); key[f"{i+1}{side}"] = f"{model}/{n:02d}"
        cells += f'<p>{side} <audio controls preload=none src="{fn}"></audio></p>'
    opts = "".join(f'<label><input type=radio name=q{i+1} value={v}> {v}</label> ' for v in ("A", "B", "seri", "dua-duanya jelek"))
    html.append(f"<section><h2>{i+1}. {text}</h2>{cells}{opts}</section>")
(root / "out/kunci-uji-buta.json").write_text(json.dumps(key, indent=1))
(dst / "index.html").write_text('<!doctype html><html lang=id><meta charset=utf-8><title>Uji buta</title><style>body{font:16px/1.5 system-ui;max-width:42rem;margin:2rem auto;padding:0 1rem}h2{font-size:1rem}section{border-top:1px solid #999;padding:.5rem 0 1rem}label{margin-right:1rem}audio{vertical-align:middle}</style><h1>Mana yang lebih natural?</h1>'
 + "".join(html) + '<button onclick="h.value=[...document.querySelectorAll(\'input:checked\')].map(e=>e.name.slice(1)+\'=\'+e.value).join(\', \')">Tampilkan hasil</button><p><textarea id=h rows=4 style="width:100%" placeholder="Salin isi kotak ini ke chat"></textarea>')

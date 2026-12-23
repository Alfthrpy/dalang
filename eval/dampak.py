"""Uji dampak dalang lawan Supertonic polos (tiket 015).
  buat i   sintesis bagian i dari 4 (jalankan i=0..3 bersamaan: taskset -c i,i+4)
  susun    ukuran otomatis, acak, tulis halaman dan kunci
  nilai    buka halaman penilaian di http://127.0.0.1:8765 (jawaban tersimpan sendiri)
  skor [folder]  hitung semua jawaban (bawaan: out/dampak)"""
import json, random, re, secrets, sys, zlib
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import numpy as np, soundfile as sf
from dampak_naskah import CERITA, TEKANAN

root = Path(__file__).resolve().parent.parent
out = root / "out/dampak"; raw, web = out / "mentah", out / "web"
SASARAN = [n % 4 for n in range(len(TEKANAN))]
random.Random(15).shuffle(SASARAN)  # kata sasaran diundi, tiap posisi sama sering


class Tersimpan:
    """Potongan yang sama (teks, suara, tempo, gaya) memakai rekaman yang sama di semua versi."""
    def __init__(self, engine):
        self.engine, self.memo, self.sample_rate = engine, {}, engine.sample_rate

    def synthesize(self, *key):
        if key not in self.memo:
            np.random.seed(zlib.crc32(repr(key).encode()))
            self.memo[key] = self.engine.synthesize(*key)
        return self.memo[key].copy()


def buat(part):
    from dalang.engine import Supertonic
    from dalang.judge import Judge
    from dalang.normalize import normalize
    from dalang.render import polish, synthesize_lines
    from dalang.script import Line, check
    asli = Supertonic(); engine, judge, sr = Tersimpan(asli), Judge(), asli.sample_rate
    raw.mkdir(parents=True, exist_ok=True)

    def dalang(lines):
        spoken, warnings = check(lines, "default", list(asli.voices()))
        clips, meta, report = synthesize_lines(engine, spoken, "F1", judge, 3)
        parts = []
        for clip, m in zip(clips, meta):
            parts += [clip, np.zeros(int(m["pause_ms"] / 1000 * sr), np.float32)]
        return np.concatenate(parts[:-1]), warnings + [r for r in report if len(r) > 2]

    def polos(text):
        return polish(engine.synthesize(normalize(text), "F1", 1.05, "netral"), sr)

    def simpan(name, versi):
        """Kenyaringan bagian bersuara disamakan; batas puncak dikenakan sama ke semua versi."""
        versi = {k: x * (0.06 / np.sqrt(np.mean(x[np.abs(x) > .01] ** 2))) for k, x in versi.items()}
        turun = min(1, *(0.98 / np.abs(x).max() for x in versi.values()))
        for k, x in versi.items():
            sf.write(raw / f"{name}_{k}.wav", x * turun, sr)

    catatan = {}
    for n in range(part, len(CERITA), 4):
        b, _ = dalang([Line(text=t, voice=v) for t, v, _ in CERITA[n]])
        c, catatan[f"cerita{n:02d}"] = dalang([Line(text=t, voice=v, **a) for t, v, a in CERITA[n]])
        simpan(f"cerita{n:02d}", {"A": polos(" ".join(t for t, _, _ in CERITA[n])), "B": b, "C": c})
    for n in range(part, len(TEKANAN), 4):
        text, words = TEKANAN[n]
        c, catatan[f"tekan{n:02d}"] = dalang([Line(text=text, emphasis=[words[SASARAN[n]]])])
        simpan(f"tekan{n:02d}", {"A": polos(text), "C": c})
    # ukuran otomatis; pendengarnya whisper-small, bukan base yang dipakai menaruh penekanan
    import pyworld as pw
    from dalang.judge import SECOND_DIR, cer
    telinga, ukur = Judge(SECOND_DIR), {}
    def nada(x):
        f0, t = pw.harvest(x.astype(np.float64), sr, f0_floor=70, f0_ceil=500)
        return f0, t
    for n in range(part, len(CERITA), 4):
        text = " ".join(t for t, _, _ in CERITA[n])
        for k in "ABC":
            x = sf.read(raw / f"cerita{n:02d}_{k}.wav", dtype="float32")[0]
            heard = " ".join(w for w, _, _ in telinga.transcribe_all([(x, sr)], SECOND_DIR)[0])
            f0 = nada(x)[0]; f0 = f0[f0 > 0]
            ukur[f"cerita{n:02d}_{k}"] = {"cer": cer(text, heard), "terdengar": heard, "detik": len(x) / sr,
                                          "sebaran_nada": float(np.std(12 * np.log2(f0)))}
    for n in range(part, len(TEKANAN), 4):
        words = TEKANAN[n][1]
        for k in "AC":
            x = sf.read(raw / f"tekan{n:02d}_{k}.wav", dtype="float32")[0]
            f0, t = nada(x); ciri = []
            letak = [telinga.locate_all([(x, sr, (w,))])[0][0] for w in words]
            for w, s in zip(words, letak):
                if not s:
                    ciri = None; break
                a, b = s[0]; suara = f0[(t >= a) & (t <= b) & (f0 > 0)]; y = x[int(a * sr):int(b * sr)]
                if not len(suara) or not len(y):
                    ciri = None; break
                ciri.append((12 * np.log2(np.median(suara)), 20 * np.log10(np.sqrt(np.mean(y ** 2)) + 1e-6), (b - a) / len(w)))
            tebak = None
            if ciri:
                z = np.array(ciri); z = (z - z.mean(0)) / (z.std(0) + 1e-6); tebak = int(z.sum(1).argmax())
            ukur[f"tekan{n:02d}_{k}"] = {"tebak": tebak, "sasaran": SASARAN[n]}
    (raw / f"bagian{part}.json").write_text(json.dumps({"catatan": catatan, "ukur": ukur}, ensure_ascii=False))


def susun():
    if list(out.glob("jawaban-*.json")):
        sys.exit("Sudah ada jawaban; menyusun ulang akan mengacaukannya. Pindahkan jawaban-*.json dulu.")
    bagian = [json.loads((raw / f"bagian{i}.json").read_text()) for i in range(4)]
    ukur = {k: v for b in bagian for k, v in b["ukur"].items()}
    catatan = {k: v for b in bagian for k, v in b["catatan"].items() if v}
    (out / "ukuran.json").write_text(json.dumps({"ukur": ukur, "catatan": catatan}, ensure_ascii=False, indent=1))
    web.mkdir(parents=True, exist_ok=True)
    for f in web.glob("*.wav"):
        f.unlink()

    def salin(name):
        fn = secrets.token_hex(6) + ".wav"
        (web / fn).write_bytes((raw / f"{name}.wav").read_bytes())
        return fn
    soal = []
    for lawan in "AB":
        sisi = [n % 2 for n in range(len(CERITA))]; random.shuffle(sisi)
        for n, c_di in enumerate(sisi):
            urut = ["C", lawan] if c_di == 0 else [lawan, "C"]
            soal.append({"jenis": "ab", "teks": " ".join(t for t, _, _ in CERITA[n]), "audio": [salin(f"cerita{n:02d}_{v}") for v in urut],
                         "pilihan": ["1", "2", "seri"], "kunci": {"lawan": lawan, "C": str(c_di + 1), "n": n}})
    random.shuffle(soal)
    tekan = [{"jenis": "tekan", "teks": TEKANAN[n][0], "audio": [salin(f"tekan{n:02d}_{k}")], "pilihan": list(TEKANAN[n][1]),
              "kunci": {"versi": k, "benar": TEKANAN[n][1][SASARAN[n]], "n": n}} for n in range(len(TEKANAN)) for k in "AC"]
    random.shuffle(tekan)
    soal = tekan + soal
    (out / "kunci.json").write_text(json.dumps([s["kunci"] | {"jenis": s["jenis"]} for s in soal]))
    umum = [{k: v for k, v in s.items() if k != "kunci"} for s in soal]
    (web / "index.html").write_text(HALAMAN.replace("__SOAL__", json.dumps(umum, ensure_ascii=False)))
    otomatis(ukur, catatan)


def otomatis(ukur, catatan):
    print("== Ukuran otomatis (bukan penilaian enak didengar)")
    for k in "ABC":
        v = [u for n, u in ukur.items() if n.startswith("cerita") and n.endswith(k)]
        print(f"{k}: CER rata-rata {100 * np.mean([u['cer'] for u in v]):.1f}% | sebaran nada {np.mean([u['sebaran_nada'] for u in v]):.1f} semitone | {np.sum([u['detik'] for u in v]):.0f} dtk")
    for k in "AC":
        v = [u for n, u in ukur.items() if n.startswith("tekan") and n.endswith(k)]
        print(f"penekanan {k}: alat menebak benar {sum(u['tebak'] == u['sasaran'] for u in v)}/{len(v)}, tak terukur {sum(u['tebak'] is None for u in v)}")
    print("catatan render:", json.dumps(catatan, ensure_ascii=False))


def skor(folder=None):
    folder = Path(folder or out)
    kunci = json.loads((folder / "kunci.json").read_text()); teks = []
    for f in sorted(folder.glob("jawaban-*.json")):
        j = json.loads(f.read_text()); teks.append(f"== {f.stem[8:]} ({len(j)}/{len(kunci)} soal)")
        for lawan, nama in (("A", "Supertonic polos"), ("B", "suara tokoh saja")):
            v = [(kunci[int(i)], a) for i, a in j.items() if kunci[int(i)].get("lawan") == lawan]
            if v:
                m, s = sum(a == k["C"] for k, a in v), sum(a == "seri" for _, a in v); p = (m + s / 2) / len(v)
                hasil = "belum lengkap" if len(v) < len(CERITA) else "BERDAMPAK" if p >= .75 else "belum terbukti"
                teks.append(f"dalang lengkap lawan {nama}: menang {m}, seri {s}, kalah {len(v) - m - s} -> {100 * p:.0f}% (batas 75%): {hasil}")
        t = {}
        for ver in "AC":
            v = [(kunci[int(i)], a) for i, a in j.items() if kunci[int(i)].get("versi") == ver]
            if len(v) == len(TEKANAN):
                t[ver] = sum(a == k["benar"] for k, a in v) / len(v)
        if len(t) == 2:
            lulus = t["C"] >= .7 and t["C"] - t["A"] >= .3
            teks.append(f"tebak penekanan: dalang {100 * t['C']:.0f}%, polos {100 * t['A']:.0f}% (batas 70% dan +30 poin): {'BERDAMPAK' if lulus else 'belum terbukti'}")
    return "\n".join(teks) or "Belum ada jawaban."


HALAMAN = """<!doctype html><html lang=id><meta charset=utf-8><meta name=viewport content="width=device-width"><title>Uji dampak dalang</title>
<style>:root{color-scheme:light dark}body{font:18px/1.5 system-ui;max-width:40rem;margin:2rem auto;padding:0 1rem}audio{width:100%}button,input{font:inherit;padding:.6rem 1rem;margin:.3rem .3rem .3rem 0}pre{white-space:pre-wrap}#s{opacity:.7}</style>
<p id=s></p><main id=m></main><script>
const S=__SOAL__;let nama,j={};const $=(t,x)=>{const e=document.createElement(t);if(x)e.textContent=x;return e};
const kirim=(p,b)=>fetch(p,{method:'POST',body:JSON.stringify(b)}).then(r=>{if(!r.ok)throw r.status;return r.json()});
function awal(){const i=$('input');i.placeholder='Nama panggilan';const b=$('button','Mulai');
b.onclick=async()=>{nama=i.value.trim();if(!nama)return;try{j=await kirim('/mulai',{nama});tampil()}catch{alert('Pakai huruf, angka, atau - saja')}};
m.replaceChildren($('h1','Uji dengar'),$('p','Pakai headphone. '+S.length+' soal, boleh berhenti dan lanjut lagi dengan nama yang sama.'),i,b)}
async function tampil(){const n=S.findIndex((_,i)=>!(i in j));s.textContent=(n<0?S.length:n)+' / '+S.length;
if(n<0){const r=await kirim('/selesai',{nama});m.replaceChildren($('h1','Selesai, terima kasih!'),$('pre',r.skor));return}
const q=S[n],k=[$('h2',q.jenis=='ab'?'Mana yang lebih enak didengar sebagai cerita?':'Kata mana yang paling ditekankan?'),$('p',q.teks)];
q.audio.forEach((f,i)=>{if(q.audio.length>1)k.push($('b','Rekaman '+(i+1)));const a=$('audio');a.controls=true;a.src=f;a.onplay=()=>document.querySelectorAll('audio').forEach(o=>o!=a&&o.pause());k.push(a)});
const dengar=new Set,bs=q.pilihan.map(p=>{const b=$('button',p);b.disabled=true;b.onclick=async()=>{bs.forEach(x=>x.disabled=true);try{await kirim('/jawab',{nama,n,p});j[n]=p;tampil()}catch{alert('Gagal menyimpan, coba lagi');bs.forEach(x=>x.disabled=false)}};return b});
k.filter(e=>e.tagName=='AUDIO').forEach(a=>a.onended=()=>{dengar.add(a);if(dengar.size==q.audio.length)bs.forEach(b=>b.disabled=false)});
k.push($('p','Pilihan aktif setelah semua rekaman diputar sampai habis.'),...bs);m.replaceChildren(...k)}awal()</script>"""


class Halaman(SimpleHTTPRequestHandler):
    def __init__(self, *a):
        super().__init__(*a, directory=str(web))  # kunci ada di luar folder ini

    def log_message(self, *a):
        pass

    def do_POST(self):
        try:
            d = json.loads(self.rfile.read(min(int(self.headers["Content-Length"]), 10000)))
            if not re.fullmatch(r"[\w-]{1,30}", d["nama"]):
                raise ValueError
            f = out / f"jawaban-{d['nama']}.json"
            j = json.loads(f.read_text()) if f.exists() else {}
            hasil = j
            if self.path == "/jawab":
                if not 0 <= int(d["n"]) < len(json.loads((out / "kunci.json").read_text())):
                    raise ValueError
                j[str(int(d["n"]))] = str(d["p"]); f.write_text(json.dumps(j, ensure_ascii=False))
            elif self.path == "/selesai":
                hasil = {"skor": skor()}
            kode = 200
        except (ValueError, KeyError, TypeError):
            kode, hasil = 400, {}
        isi = json.dumps(hasil).encode()
        self.send_response(kode); self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(isi))); self.end_headers(); self.wfile.write(isi)


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else ""
    if mode == "buat": buat(int(sys.argv[2]))
    elif mode == "susun": susun()
    elif mode == "skor": print(skor(*sys.argv[2:3]))
    elif mode == "nilai":
        print("Buka http://127.0.0.1:8765 (Ctrl+C untuk berhenti)", flush=True)
        ThreadingHTTPServer(("127.0.0.1", 8765), Halaman).serve_forever()
    else: sys.exit(__doc__)

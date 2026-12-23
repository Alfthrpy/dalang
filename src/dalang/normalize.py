"""Teks tulis -> teks ucap bahasa Indonesia."""
import re

SATUAN = "nol satu dua tiga empat lima enam tujuh delapan sembilan".split()
BULAN = ("Januari Februari Maret April Mei Juni Juli Agustus September "
         "Oktober November Desember").split()
UNIT = {"km/jam": "kilometer per jam", "°C": "derajat Celsius", "km": "kilometer",
        "cm": "sentimeter", "mm": "milimeter", "kg": "kilogram", "ml": "mililiter",
        "m": "meter", "g": "gram", "%": "persen"}
SINGKATAN = {"dll": "dan lain-lain", "dsb": "dan sebagainya", "dst": "dan seterusnya",
             "yg": "yang", "dgn": "dengan", "tdk": "tidak", "sbg": "sebagai",
             "Prof.": "Profesor", "Jl.": "Jalan", "No.": "nomor", "Bpk.": "Bapak"}
# Nama huruf dengan aksen paling sering terdengar benar di Supertonic (tiket 017, eval/singkatan.py)
HURUF = dict(zip("ABCDEFGHIJKLMNOPQRSTUVWXYZ",
                 "a bé cé dé é ef gé ha i jé ka el em én o pé ki er es té u fé wé eks yé zet".split()))
# Singkatan tanpa vokal selalu dieja. Yang bervokal bisa dibaca sebagai kata (KUR, SIM, HAM)
# atau huruf besar untuk penekanan (TIDAK), jadi hanya yang terdaftar di sini yang dieja.
DIEJA = set("APBD APBN ASN ATM BCA BI BNI BRI BUMD BUMN DIY DKI HUT IGD IKN IMB IPA IPB IPS ITB KAI KUA KUHP "
            "MUI NIB NU OJK OTT PMI PNI RSUD RUU SMA SMU SPBU TNI UAS UGD UGM UI UMKM UMP UMR UTBK UTS UU UUD "
            "WIB WIT".split())
KHUSUS = {"AC": "a sé", "WC": "wé sé", "CV": "sé fé", "TV": "tivi", "KG": "kilogram", "KM": "kilometer",
          "CM": "sentimeter"}
BUKAN = {"DR", "HM", "HMM", "PST", "PSST", "SST", "SSST", "BRR", "GRR", "WKWK"}  # gelar dan seruan
NUM = r"\d{1,3}(?:\.\d{3})+(?:,\d+)?|\d+(?:,\d+)?"


def spell(n: int) -> str:
    if n < 10:
        return SATUAN[n]
    if n < 12:
        return "sepuluh" if n == 10 else "sebelas"
    if n < 20:
        return f"{SATUAN[n - 10]} belas"
    for size, name in ((10**12, "triliun"), (10**9, "miliar"), (10**6, "juta"),
                       (1000, "ribu"), (100, "ratus"), (10, "puluh")):
        if n >= size:
            head, rest = divmod(n, size)
            front = f"se{name}" if head == 1 and size in (100, 1000) else f"{spell(head)} {name}"
            return f"{front} {spell(rest)}" if rest else front


def _digits(s: str) -> str:
    return " ".join(SATUAN[int(c)] for c in s)


def _number(s: str) -> str:
    whole, _, frac = s.replace(".", "").partition(",")
    if (len(whole) > 1 and whole[0] == "0") or len(whole) > 15:
        words = _digits(whole)  # nomor telepon, kode
    else:
        words = spell(int(whole))
    return f"{words} koma {_digits(frac)}" if frac else words


def _date(day: str, month: str, year: str, original: str) -> str:
    if not (1 <= int(month) <= 12 and 1 <= int(day) <= 31):
        return original
    return f"{spell(int(day))} {BULAN[int(month) - 1]} {spell(int(year))}"


def _time(m: re.Match) -> str:
    hour, minute = int(m["h"]), int(m["m"])
    words = spell(hour)
    if minute:
        words += f" lewat {spell(minute)}" if minute < 10 else f" {spell(minute)}"
    return (m["prefix"] or "") + words


RULES = [
    # tanggal
    (r"\b(\d{4})-(\d{2})-(\d{2})\b", lambda m: _date(m[3], m[2], m[1], m[0])),
    (r"\b(\d{1,2})[/-](\d{1,2})[/-](\d{4})\b", lambda m: _date(m[1], m[2], m[3], m[0])),
    # jam: HH:MM selalu; HH.MM hanya setelah "pukul"/"jam"
    (r"(?P<prefix>\b(?i:pukul|jam)\s+)(?P<h>[01]?\d|2[0-3])[.:](?P<m>[0-5]\d)\b", _time),
    (r"(?P<prefix>)\b(?P<h>[01]?\d|2[0-3]):(?P<m>[0-5]\d)\b", _time),
    # uang
    (rf"\bRp\.?\s?({NUM})(\s(?:ribu|juta|miliar|triliun))?",
     lambda m: f"{_number(m[1])}{m[2] or ''} rupiah"),
    # ordinal
    (r"\bke-(\d+)\b", lambda m: "pertama" if m[1] == "1" else "ke" + spell(int(m[1]))),
    # nomor berawalan nol, boleh dipisah spasi
    (r"\b0\d*(?:[ -]\d{2,})+\b", lambda m: _digits(re.sub(r"\D", "", m[0]))),
    # rentang dan minus
    (rf"\b({NUM})\s?[-–]\s?(?=\d)", lambda m: f"{m[1]} sampai "),
    (r"(?<![\w-])-(?=\d)", lambda m: "minus "),
    # angka + satuan
    (rf"\b({NUM})\s?(km/jam|°C|%|(?:km|cm|mm|kg|ml|m|g)\b)",
     lambda m: f"{_number(m[1])} {UNIT[m[2]]}"),
    (NUM, lambda m: _number(m[0])),
]


def _acronym(m: re.Match) -> str:
    word, suffix = m[1].upper(), f" {m[2]}" if m[2] else ""
    if word in KHUSUS:
        return KHUSUS[word] + suffix
    if word.lower() in SINGKATAN:
        return SINGKATAN[word.lower()] + suffix
    roman = set(word) <= set("XV")
    if word in DIEJA or not (set(word) & set("AIUEO") or roman or word in BUKAN):
        return " ".join(HURUF[c] for c in word) + suffix
    return m[0]


def _words(text: str, table: dict, flags: int = 0) -> str:
    if not table:
        return text
    keys = "|".join(re.escape(k) for k in sorted(table, key=len, reverse=True))
    lookup = {k.lower(): v for k, v in table.items()} if flags & re.I else table
    return re.sub(rf"(?<!\w)(?:{keys})(?!\w)",
                  lambda m: lookup[m[0].lower() if flags & re.I else m[0]], text, flags=flags)


def normalize(text: str, say_as: dict[str, str] | None = None) -> str:
    text = _words(text, say_as or {}, re.I)
    # titik singkatan di akhir kalimat tetap menjadi titik kalimat
    text = re.sub(r"\b(dll|dsb|dst)\.(?=\s+[a-z])", r"\1", text)
    text = _words(text, SINGKATAN)
    for pattern, replace in RULES:
        text = re.sub(pattern, replace, text)
    # ejaan dari say_as tidak disentuh lagi
    kept = set(re.findall(r"\w+", " ".join((say_as or {}).values())))
    return re.sub(r"\b([A-Z]{2,5}|PP[hn])(nya|ku|mu)?\b", lambda m: m[0] if m[0] in kept else _acronym(m), text)

import pytest
from dalang.normalize import normalize, spell


@pytest.mark.parametrize("n,want", [
    (0, "nol"), (7, "tujuh"), (10, "sepuluh"), (11, "sebelas"), (17, "tujuh belas"),
    (20, "dua puluh"), (100, "seratus"), (111, "seratus sebelas"), (250, "dua ratus lima puluh"),
    (1000, "seribu"), (2026, "dua ribu dua puluh enam"), (1_000_000, "satu juta"),
    (2_350_000, "dua juta tiga ratus lima puluh ribu"), (10**9, "satu miliar"), (10**12, "satu triliun"),
])
def test_spell(n, want):
    assert spell(n) == want


@pytest.mark.parametrize("text,want", [
    ("Ada 3 kucing.", "Ada tiga kucing."),
    ("Harganya Rp2.350.000.", "Harganya dua juta tiga ratus lima puluh ribu rupiah."),
    ("Modal Rp 1,5 juta saja", "Modal satu koma lima juta rupiah saja"),
    ("Nilainya 3,14.", "Nilainya tiga koma satu empat."),
    ("Naik 25% hari ini", "Naik dua puluh lima persen hari ini"),
    ("Tanggal 17/8/1945.", "Tanggal tujuh belas Agustus seribu sembilan ratus empat puluh lima."),
    ("Rilis 2026-12-22", "Rilis dua puluh dua Desember dua ribu dua puluh enam"),
    ("Kumpul pukul 09.00 ya", "Kumpul pukul sembilan ya"),
    ("Mulai 14:30.", "Mulai empat belas tiga puluh."),
    ("Jam 7:05 pagi", "Jam tujuh lewat lima pagi"),
    ("Jaraknya 5 km lagi", "Jaraknya lima kilometer lagi"),
    ("Beratnya 2,5 kg.", "Beratnya dua koma lima kilogram."),
    ("Suhu 30°C", "Suhu tiga puluh derajat Celsius"),
    ("Laju 60 km/jam", "Laju enam puluh kilometer per jam"),
    ("Usia 5-10 tahun", "Usia lima sampai sepuluh tahun"),
    ("Suhu -5 derajat", "Suhu minus lima derajat"),
    ("Juara ke-3 dan ke-1", "Juara ketiga dan pertama"),
    ("Telepon 0812 3456", "Telepon nol delapan satu dua tiga empat lima enam"),
    ("Apel, jeruk, dll.", "Apel, jeruk, dan lain-lain."),
    ("Orang yg baik dgn Prof. Budi di Jl. Mawar No. 5",
     "Orang yang baik dengan Profesor Budi di Jalan Mawar nomor lima"),
    ("Bikin NPWP dan NIB.", "Bikin én pé wé pé dan én i bé."),
    ("KTP-nya mana? KTPnya!", "ka té pé-nya mana? ka té pé nya!"),
    ("Lapor PPh di PT itu", "Lapor pé pé ha di pé té itu"),
    ("Beli AC dan TV", "Beli a sé dan tivi"),
    ("Urus KUR, SIM, dan HAM", "Urus KUR, SIM, dan HAM"),
    ("TIDAK! LARI!", "TIDAK! LARI!"),
    ("Abad XX dan bab III", "Abad XX dan bab III"),
    ("HMM, DR. Budi", "HMM, DR. Budi"),
    ("Orang YG baik", "Orang yang baik"),
    ("Beratnya 5 KG", "Beratnya lima kilogram"),
    ("Anak-anak lari.", "Anak-anak lari."),
    ("<laugh> Lucu sekali.", "<laugh> Lucu sekali."),
])
def test_normalize(text, want):
    assert normalize(text) == want


def test_say_as_wins_over_rules():
    assert normalize("Buka API v2 di Jl. A", {"API": "a pe i", "v2": "versi dua", "Jl.": "jalur"}) \
        == "Buka a pe i versi dua di jalur A"


def test_say_as_only_whole_words():
    assert normalize("Apik API", {"api": "a pe i"}) == "Apik a pe i"


def test_say_as_wins_over_acronyms():
    assert normalize("Urus NIB dan KTP", {"NIB": "NIB"}) == "Urus NIB dan ka té pé"
    assert normalize("Urus KUR", {"KUR": "ka u er"}) == "Urus ka u er"

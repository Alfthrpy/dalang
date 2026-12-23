"""Naskah uji dampak (tiket 015). Ditulis sekali jalan; jangan disetel setelah mendengar hasilnya.
CERITA: potongan berisi baris (teks, suara, arahan). TEKANAN: (kalimat, 4 kata calon)."""
N = "default"
CERITA = [
    [("Hujan turun sejak sore.", N, {}), ('"Kak, lampunya mati lagi," bisik Dini.', "F4", {"emotion": "takut"}), ('"Tenang, kakak ada di sini."', "M1", {"emotion": "tenang", "emphasis": ["di sini"]})],
    [("Pintu gudang itu terbuka lebar.", N, {}), ('"Siapa yang mengambil kuncinya?"', "M5", {"emotion": "marah", "emphasis": ["siapa"]}), ("Tidak ada yang berani menjawab.", N, {"pace": "lambat"})],
    [("Amplop itu akhirnya dibuka.", N, {}), ('"Aku lulus! Bu, aku lulus!"', "F2", {"emotion": "senang", "emphasis": ["lulus"]}), ("Ibunya langsung memeluknya erat.", N, {})],
    [("Kursi di ujung meja itu kosong.", N, {"pace": "lambat"}), ('"Biasanya Kakek duduk di sana," kata Bimo pelan.', "M4", {"emotion": "sedih"}), ("Semua orang menunduk.", N, {"emotion": "sedih"})],
    [("Air sungai naik dengan cepat.", N, {"pace": "cepat"}), ('"Cepat naik ke atap! Sekarang!"', "M1", {"emotion": "panik", "emphasis": ["sekarang"]}), ("Mereka berlari tanpa menoleh.", N, {"pace": "cepat"})],
    [("Penjual tua itu tersenyum.", N, {}), ('"Ambil saja, Nak, tidak usah bayar."', "M5", {"emotion": "tenang"}), ('"Sungguh? Terima kasih banyak, Pak!"', "F4", {"emotion": "senang", "emphasis": ["sungguh"]})],
    [("Langkah kaki terdengar dari lantai atas.", N, {"pace": "lambat"}), ('"Bukannya rumah ini kosong?"', "F2", {"emotion": "takut", "emphasis": ["kosong"]}), ("Langkah itu tiba-tiba berhenti.", N, {"pause_after_ms": 800})],
    [("Rapat sudah berjalan dua jam.", N, {}), ('"Bukan saya yang menandatangani surat itu."', "M4", {"emotion": "marah", "emphasis": ["bukan"]}), ('"Lalu siapa?" tanya Bu Ratna.', "F5", {"emphasis": ["siapa"]})],
    [("Kereta terakhir mulai bergerak.", N, {}), ('"Jangan lupa menulis surat," ucapnya.', "F5", {"emotion": "sedih", "emphasis": ["surat"]}), ("Peluit panjang menelan suaranya.", N, {"pace": "lambat"})],
    [("Anak kucing itu keluar dari balik kardus.", N, {}), ('"Lihat, dia masih hidup!"', "F4", {"emotion": "senang", "emphasis": ["hidup"]}), ('"Pelan-pelan, nanti dia kaget."', "M1", {"emotion": "tenang"})],
    [("Asap mulai masuk dari celah pintu.", N, {}), ('"Bangun! Dapurnya terbakar!"', "F2", {"emotion": "panik", "emphasis": ["terbakar"]}), ("Ayah meloncat dari tempat tidur.", N, {"pace": "cepat"})],
    [("Malam itu bintang tampak sangat dekat.", N, {"emotion": "tenang"}), ('"Dulu ayahmu juga suka duduk di sini," kata Nenek.', "F5", {"emotion": "tenang", "emphasis": ["ayahmu"]}), ("Rani diam mendengarkan.", N, {})],
    [("Gelas itu pecah di lantai.", N, {}), ('"Sudah berapa kali Ibu bilang, jangan berlari!"', "F5", {"emotion": "marah", "emphasis": ["jangan"]}), ('"Maaf, Bu," jawab Arif lirih.', "M1", {"emotion": "sedih"})],
    [("Peta itu ternyata terbalik.", N, {}), ('"Jadi selama ini kita berjalan ke selatan?"', "M4", {"emphasis": ["selatan"]}), ('"Aku sudah bilang dari tadi!"', "F2", {"emotion": "marah", "emphasis": ["sudah"]})],
    [("Dokter keluar dari ruang operasi.", N, {"pause_after_ms": 700}), ('"Bagaimana keadaan adik saya, Dok?"', "F2", {"emotion": "takut"}), ('"Dia selamat."', "M5", {"emotion": "tenang", "emphasis": ["selamat"], "pace": "lambat"})],
    [("Perahu kecil itu oleng diterjang ombak.", N, {}), ('"Pegang talinya, jangan dilepas!"', "M5", {"emotion": "panik", "emphasis": ["jangan"]}), ("Langit di depan mereka semakin gelap.", N, {})],
    [("Kotak musik itu masih berbunyi.", N, {"pace": "lambat"}), ('"Ini satu-satunya peninggalan Ibu," katanya.', "F4", {"emotion": "sedih", "emphasis": ["Ibu"]}), ("Ia menutupnya dengan hati-hati.", N, {})],
    [("Peluit akhir dibunyikan.", N, {}), ('"Kita juara! Kita benar-benar juara!"', "M1", {"emotion": "senang", "emphasis": ["juara"]}), ("Seluruh kampung turun ke jalan.", N, {})],
    [("Telepon berdering tepat tengah malam.", N, {}), ('"Jangan buka pintunya," kata suara itu.', "M5", {"emphasis": ["jangan"], "pace": "lambat"}), ('"Ini siapa?"', "F4", {"emotion": "takut"})],
    [("Warung itu hampir tutup.", N, {}), ('"Masih ada nasi, Mbak?"', "M4", {}), ('"Tinggal satu porsi, untuk Mas saja."', "F2", {"emotion": "tenang", "emphasis": ["satu"]})],
]
TEKANAN = [
    ("Rina membeli sepeda merah kemarin.", ("Rina", "membeli", "sepeda", "merah")),
    ("Ayah menyimpan kunci di laci meja.", ("Ayah", "menyimpan", "kunci", "laci")),
    ("Besok kami berangkat ke Bandung naik kereta.", ("Besok", "kami", "Bandung", "kereta")),
    ("Paman menjual tiga kambing di pasar.", ("Paman", "menjual", "tiga", "pasar")),
    ("Dokter meminta pasien minum obat malam ini.", ("Dokter", "pasien", "obat", "malam")),
    ("Kakak memasak sayur untuk tetangga baru.", ("Kakak", "memasak", "sayur", "tetangga")),
    ("Guru itu meminjam buku sejarah milik Dewi.", ("Guru", "meminjam", "sejarah", "Dewi")),
    ("Mereka menunggu bus di depan sekolah.", ("Mereka", "menunggu", "bus", "sekolah")),
    ("Nenek menanam mawar putih di halaman.", ("Nenek", "menanam", "putih", "halaman")),
    ("Budi menelepon polisi tadi pagi.", ("Budi", "menelepon", "polisi", "pagi")),
    ("Adik menemukan dompet hitam di taman.", ("Adik", "menemukan", "hitam", "taman")),
    ("Petani memanen jagung lebih cepat tahun ini.", ("Petani", "memanen", "jagung", "cepat")),
]

# 017: Ejaan singkatan otomatis
Status: done
Spec: SPEC-002

Singkatan seperti NPWP dan NIB sering salah ucap ("NP2P", "NB") karena dikirim mentah ke model.

## Acceptance criteria
- [x] Ejaan nama huruf dipilih dari pengukuran, bukan tebakan (`eval/singkatan.py`)
- [x] Singkatan yang dibaca sebagai kata (KUR, SIM, HAM), huruf besar untuk penekanan (TIDAK), dan angka Romawi tidak dieja
- [x] `say_as` tetap menang; `{"NIB": "NIB"}` membiarkan singkatan apa adanya
- [x] Juri menganggap "NPWP", "npwp", dan "en pewepe" sama
- [x] Lebih baik dari sebelumnya di kalimat yang tidak dipakai memilih ejaan (`eval/singkatan_akhir.py`)

## Hasil
Pendengar: Whisper small, satu klip sekali dengar.

| Uji | Mentah | Tanpa aksen (`en pe we pe`) | Beraksen (`én pé wé pé`) |
|---|---|---|---|
| 12 singkatan, 4 suara | 42/48 | 44/48 | 46/48 |

| Kalimat wajar, 4 suara | Lama | Baru |
|---|---|---|
| NPWP | 5/8 | 8/8 |
| NIB | 0/8 | 8/8 |
| UMKM | 4/4 | 3/4 |
| BPJS | 3/4 | 3/4 |
| Semua | 12/24 | 22/24 |

## Catatan
- Aturan: singkatan 2-5 huruf besar tanpa vokal selalu dieja; yang bervokal hanya bila terdaftar di `DIEJA`. Singkatan bervokal baru perlu ditambahkan ke daftar itu atau lewat `say_as`.
- Penilaian `eval/singkatan.py` diubah sesudah hasil pertama dilihat: semula harus tertulis persis "KTP", lalu dibandingkan menurut bunyi karena "ka tepe" ikut dihitung salah.
- Skor menurut Whisper, yang mengenal singkatan umum; belum dinilai telinga. Selisih UMKM (satu klip) terlalu kecil untuk disimpulkan.
- Belum beres: "KUR" (kata) dan "japri" masih sering terdengar salah.

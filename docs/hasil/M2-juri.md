# M2: juri (2026-12-22)
Laptop i5-10300H. Skrip: `eval/stt.py`, `eval/stt_varian.py`, `eval/n_versi.py`, `eval/rtf_total.py`.

## Pendengar (Whisper int8, 2 thread di 1 core)
24 rekaman manusia FLEURS id_id validation (CC BY 4.0) dan 10 keluaran Supertonic.

| Model | CER median manusia | CER p90 manusia | CER median Supertonic | detik/klip | RAM |
|---|---|---|---|---|---|
| tiny | 0,19 | 0,51 | 0,025 | 1,3-1,6 | 266 MB |
| base | 0,089 | 0,37 | 0,006 | 2,4-3,1 | 338 MB |
| small | 0,056 | 0,16 | 0,000 | 5,4-6,4 | 793 MB |

- `no_repeat_ngram_size=4` menghentikan ulangan tak berujung (CER maks manusia 11 -> 0,50). Jendela lebih pendek tidak mempercepat.
- Ambang: CER > 0,2 dan lebih dari 2 huruf. Di rekaman manusia `base` masih salah menuduh 6 dari 24 (nama dan istilah asing).
- Baris pendek (6 frasa x 3 seed): `base` menandai 10 dari 18, `small` 3. Maka `base` dulu, `small` hanya bila curiga.

## Apakah mencoba beberapa kali menolong? (50 kalimat `eval/final.txt`, 2 seed, `base`)
Versi 1 gagal 1 dari 50; versi 2 gagal di kalimat yang sama; **0 terselamatkan**. Median selisih CER antar-versi 0.
CER rata-rata 0,0325 (versi 1) -> 0,020 (terbaik dari 2), terutama dari kalimat yang gagal itu.
Kalimat itu lolos bila diperlambat, ganti suara, atau disusun ulang (satu contoh saja). Karena itu ulangan sekarang mengubah tempo.

## RTF ujung ke ujung (10 kalimat, 2 thread di 1 core, hanya `base`)
| Langkah | tanpa juri | dengan juri |
|---|---|---|
| 8 | 0,80 | 1,13 |
| 5 | 0,55 | 0,90 |
Pendengar kedua menambah sekitar 6 detik untuk tiap baris yang dicurigai; belum diukur ujung ke ujung.

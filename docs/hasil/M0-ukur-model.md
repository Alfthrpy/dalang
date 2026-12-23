# M0: hasil ukur model (2026-12-22)
Laptop i5-10300H, bukan VM. RTF = waktu proses / durasi audio, satu ulangan per kalimat. Skrip: `eval/bench.py`.

| Model | CPU | Kalimat | RTF median | RTF terburuk | RAM puncak |
|---|---|---|---|---|---|
| Supertonic 3, 8 langkah | 2 thread, 1 core | 10 | 0,64 | 0,69 | 527 MB |
| Supertonic 3, 5 langkah | 2 thread, 1 core | 10 | 0,45 | 0,48 | 526 MB |
| Supertonic 3, 3 langkah | 2 thread, 1 core | 4 | 0,33 | 0,35 | 512 MB |
| Pocket Indonesian 6L | 2 thread, 1 core | 10 | 0,55 | 0,57 | 1224 MB |
| Supertonic 3, 8 langkah | 2 core | 4 | 0,40 | 0,48 | 516 MB |
| Supertonic 3, 5 langkah | 2 core | 4 | 0,28 | 0,30 | 512 MB |
| Pocket Indonesian 6L | 2 core | 4 | 0,41 | 0,42 | 1225 MB |

Waktu muat: Supertonic sekitar 0,8 detik, Pocket 5,5-5,9 detik.

## Variasi dan kontrol
Skrip: `eval/variasi.py`. Sampel kecil, indikasi saja.
- Supertonic: durasi **identik** antar-seed; nada median bergeser 180-193 Hz pada kalimat tanya. Rentang nada 8-9 semitone. Ada `speed`.
- Pocket: durasi berubah antar-seed (3,3-4,0 detik), nada hampir tetap. Rentang nada 2-3 semitone pada kalimat tanya, jadi kemungkinan terdengar datar. Suara contoh lain 4-6 semitone. Tidak ada kontrol tempo di API.
- Tag `<laugh>`, `<sigh>`, `<breath>` mengubah hasil, tetapi belum dipastikan bunyinya sesuai.
- Tidak ada kontrol emosi langsung di kedua model.

## Arti untuk rencana
- Pada 1 core fisik tidak ada yang mencapai gerbang RTF 0,3. N versi hanya muat 1-2 dalam target RTF 1,0, sebelum juri dihitung.
- Variasi tempo Supertonic harus datang dari `speed` atau pemecahan kalimat, bukan dari seed.
- Belum diuji: ONNX int8 Pocket, kuantisasi Supertonic, VM asli.

## Uji buta putaran 1 (pemilik, 10 kalimat): tidak dipakai untuk keputusan
Mentah: Supertonic 6 menang, Pocket 1, seri 3 (skor 7,5 : 2,5). Supertonic berada di posisi A pada 9 dari 10 soal dan semua pilihan non-seri adalah A, jadi pengaruh model tidak bisa dipisahkan dari pengaruh posisi. Skrip diperbaiki: posisi seimbang, urutan soal diacak.

## Uji buta putaran 2 (pemilik, 10 kalimat, posisi seimbang)
Supertonic 7 menang, Pocket 1, seri 2 (skor 8 : 2). Supertonic menang 4 kali di posisi A dan 3 kali di posisi B. Penilaian sama dengan putaran 1 pada 8 dari 10 kalimat.
Pocket menang di "Bukan aku yang mengambil uangnya, tapi dia." (penekanan kontras). Seri di kalimat sedih dan kalimat nama.
Batasan: satu pendengar, audio yang sama di kedua putaran, satu suara per model (Supertonic F1, Pocket suara pria).

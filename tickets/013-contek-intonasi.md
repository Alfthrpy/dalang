# 013: Contek intonasi manusia
Status: dihentikan
Spec: SPEC-002

## Acceptance criteria
- [x] Nada, tempo, dan tenaga rekaman bisa dipindahkan ke suara Supertonic (`eval/contek.py`)
- [ ] Diuji dengan rekaman berakting (INESCO)
- [x] Pemilik menilai: distorsi (2026-12-23)
- [ ] Bila berhasil: rancang kumpulan intonasi yang bisa dipilih agen

## Catatan
INESCO: https://data.mendeley.com/datasets/hzrznx3xs5/1 , DOI 10.17632/hzrznx3xs5.1, data berlisensi CC BY 4.0 (artikelnya CC BY-NC), 4 pemain teater, 2.400 WAV, 1,33 GB. Senang 001-211, marah 212-401, sedih 402-600.
Unduhan file dilindungi anti-bot, jadi diunduh pemilik lewat browser.
Uji mekanisme dengan 2 rekaman FLEURS (bukan akting): korelasi nada hasil dengan manusia 0,81 dan 0,79.

Uji dengar 7-contek (2026-12-23): pemilik menilai jelek, terdengar distorsi. Ada potongan yang diperlambat sampai 2,8x (kemungkinan salah satu penyebab, belum dipastikan). `out/kirim/8-urai-distorsi.wav` mengurai tiap langkah: 1 TTS polos, 2 vocoder WORLD tanpa ubahan, 3 nada saja, 4 semua (cara lama), 5 PSOLA tanpa vocoder dengan tempo dibatasi.

Hasil uji urai (2026-12-23): pemilik menilai nomor 1-2 aman, 3, 4, 5 rusak. Vocoder tanpa ubahan bukan penyebab; menyalin nada manusia mentah-mentah yang merusak, juga tanpa vocoder (PSOLA). Jalur contek dihentikan. Belum dicoba: kontur yang dihaluskan dan dipersempit (diperkirakan kembali datar).

# 2026-12-23: Uji dampak dan persiapan rilis

## Dikerjakan
- Tiket 013 dihentikan (menyalin nada manusia merusak suara). Tiket 014: gaya `senang`/`semangat` terpasang.
- Tiket 015: dalang lengkap 75% lawan Supertonic polos, 55% lawan suara tokoh saja; penekanan 58% lawan 42%. Satu pendengar.
- README, LICENSE, dan bukti eval disiapkan untuk repo publik.

## Belum / jebakan
- Emosi dan penekanan DSP belum terbukti berdampak. Jangan diklaim di README.
- Suara M3 dicurigai kurang jelas; belum diuji dengan kalimat yang sama seperti F1.
- `test_speak_over_stdio` dulu labil karena memakai 3 langkah (ucapan kabur, 7 dari 40 gagal menemukan kata); sekarang 8 langkah seperti bawaan (0 dari 24).
- Supertonic diarsipkan pembuatnya; unduhan memakai `supertone-oss-archive` dengan revisi terkunci.
- Pembanding ElevenLabs dan Gemini (tiket 002) belum ada.

## Berikutnya
1. Tiket 016: penekanan yang terdengar, dengan kalimat uji baru.
2. Tiket 014: pemilik menilai `out/kirim/13-cari-marah.wav`.
3. Tiket 010: minimal 5 pendengar dan LLM kecil sebagai sutradara.

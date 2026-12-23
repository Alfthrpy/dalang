# 2026-12-22: Perencanaan

## Dikerjakan
- Arah dari pemilik: TTS hybrid lewat MCP atau tool call, LLM generik sebagai sutradara (minimal sekelas DeepSeek V4.1 Flash), jalan di 2 vCPU / 16 GB tanpa GPU, kualitas mendekati TTS besar.
- Rencana, spec, dan tiket ditulis. Tiket 001 (ukur model) selesai.

## Belum / jebakan
- Angka target di PLAN adalah usulan agen, belum disetujui pemilik.
- Keputusan pemilik soal lisensi, pembanding, dan jumlah suara ada di akhir PLAN.
- Hasil ukur kecepatan (`docs/hasil/`) berasal dari laptop, belum dari VM.
- `../vault` adalah symlink sementara ke folder ini; hapus setelah sesi lama ditutup.
- Belum `git init`.

## Berikutnya
1. Pemilik menilai `out/kirim/4-enam-emosi.wav`, `5-tebak-penekanan.wav`, `6-cerita-m3-deepseek.wav`. Menutup tiket 008.
2. Ukur ulang RTF dialog saat mesin sepi (`eval/profil.py`); sintesis potongan pendek sekitar 1,5 detik per potongan.
3. Lalu M4 (tiket 010, 30 tugas LLM). Tiket 002 menunggu `.env`.

# 008: Penekanan dan pemoles DSP
Status: doing
Spec: SPEC-002, SPEC-003

## Acceptance criteria
- [x] Letak kata dalam audio ditemukan dengan andal
- [x] Perubahan nada, durasi, dan energi dalam batas SPEC-002
- [ ] Uji penekanan mencapai target
- [ ] Uji buta: hasil DSP tidak kalah natural dari versi tanpa DSP

## Catatan
Letak kata: `eval/letak_kata.py`, 32 dari 34 ketemu, meleset median 0,03-0,06 detik. Batas SPEC-002 diperbarui mengikuti yang didengar pemilik. Sisa: uji penekanan dan uji buta DSP oleh pendengar (`out/kirim/5-tebak-penekanan.wav`: urutan uang, aku, kemarin, mengambil).

# 2026-12-23: Ejaan singkatan

## Dikerjakan
- Tiket 017: singkatan dieja otomatis di `normalize.py`; `canonical` di `judge.py` menyamakan "NPWP", "npwp", dan ejaannya.

## Belum / jebakan
- Belum dinilai telinga; angka berasal dari Whisper small.
- `test_cheerful_line_uses_another_style_but_keeps_the_voice_pitch` gagal sekali pada kode sebelum perubahan ini, lalu lolos: tampaknya labil.
- "KUR" dan "japri" masih sering terdengar salah.

## Berikutnya
1. Pemilik mendengarkan singkatan versi lama lawan baru.
2. Tiket 016.

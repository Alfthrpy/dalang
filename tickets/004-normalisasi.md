# 004: Normalisasi teks
Status: done
Spec: SPEC-002

## Acceptance criteria
- [x] Test untuk angka, uang, tanggal, jam, persen, satuan, singkatan
- [x] `say_as` menang atas aturan otomatis
- [x] Dicek dulu apa yang sudah ditangani model, agar tidak dikerjakan dua kali

## Catatan
SDK Supertonic tidak menangani angka, uang, atau singkatan Indonesia (dibaca dari `core.py`), jadi semuanya di `normalize.py`. Belum dicek telinga: angka mentah lawan yang dinormalisasi.

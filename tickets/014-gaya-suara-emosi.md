# 014: Gaya suara sebagai tombol emosi
Status: doing
Spec: SPEC-002

Ide: vektor gaya Supertonic (style_ttl 50x256, style_dp 8x16) bisa dicampur atau dicari. Bila ada arah yang terdengar marah/sedih/senang, simpan sebagai gaya per emosi; kecepatan tidak berubah dan tanpa GPU.

## Acceptance criteria
- [x] Terbukti campuran gaya mengubah prosodi dan kata tetap utuh (`eval/gaya.py`: rentang nada 14-26 semitone)
- [x] Pemilik menilai 9-gaya-suara: nomor 5 (campuran) paling beremosi, tapi suaranya jadi beda
- [x] 10-jati-diri: pemilik memilih nomor 6 (setengah campuran, nada dikembalikan): "lumayan"
- [x] 11-uji-resep: pemilik mendengar "semangat"; dipasang sebagai emosi `senang`/`semangat` (F1 dan M3 dites otomatis; kalimat marah ikut terdengar riang)
- [ ] Gaya untuk marah, sedih, tenang dicari agar mendekati rekaman berakting (INESCO)
- [ ] Pemilik menilai emosi yang dihasilkan

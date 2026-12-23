# 015: Uji dampak pendekatan dalang
Status: done
Spec: SPEC-003

Apakah lapisan dalang (suara tokoh, emosi, penekanan) membuat hasil lebih baik daripada Supertonic polos?
A = Supertonic polos, satu suara. B = suara per tokoh saja. C = dalang lengkap.

## Aturan (dikunci 2026-12-23, sebelum audio dibuat)
- A-C dan B-C, masing-masing 20 pasang, posisi seimbang dan diacak. Seri dihitung setengah. Berdampak bila C mendapat >= 75% (15 dari 20).
- B-C yang menguji emosi dan penekanan; menang dari A saja bisa karena pergantian suara.
- Tebak penekanan, 4 pilihan: versi dalang >= 70% benar dan minimal 30 poin di atas versi polos.
- Naskah baru, arahan ditulis sekali jalan, tidak ada hasil yang dipilih atau dibuang.

## Acceptance criteria
- [x] Audio, halaman, dan ukuran otomatis jadi dari satu alur (`eval/dampak.py`)
- [x] Pemilik selesai menilai
- [x] Hasil ditulis di `docs/hasil/M4-uji-dampak.md`
- [x] Pemilik memutuskan: versi sekarang difinalkan apa adanya; perbaikan penekanan (016) dan emosi (014) untuk pengembangan berikutnya

## Catatan
- Arahan ditulis Claude Opus, bukan LLM minimal; jadi ini batas atas untuk sutradara kecil.
- Ukuran otomatis tidak menilai "lebih enak didengar"; itu tetap telinga manusia.

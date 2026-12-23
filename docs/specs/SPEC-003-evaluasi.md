# SPEC-003: Evaluasi

## Set kalimat
- `eval/m0.txt`: 10 kalimat sulit untuk M0 (pertanyaan, penekanan, angka, kata serapan, nama, emosi, kalimat panjang).
- `eval/final.txt`: 50 kalimat, dibuat sebelum M2 dan tidak dipakai untuk menyetel.

## Performa
Jalankan dengan 2 core (`taskset`) dan jumlah thread dibatasi 2. Catat RTF median dan terburuk, waktu muat, RAM puncak, dan CPU yang dipakai. Buang satu putaran pemanasan.

## Uji buta
- Nama file acak, urutan diacak, loudness disamakan. Kunci jawaban disimpan terpisah.
- Pendengar memilih A, B, atau seri; seri dihitung setengah.
- M0 cukup pemilik proyek. Hasil akhir (M4) minimal 5 pendengar.

## Penekanan
Kalimat sama dengan kata tekanan berbeda; pendengar menebak kata yang ditekankan.

## LLM
30 tugas ("bacakan ini dengan nada kecewa") ke LLM minimal. Ukur: panggilan valid, arahan masuk akal, berhasil memperbaiki setelah pesan kesalahan.

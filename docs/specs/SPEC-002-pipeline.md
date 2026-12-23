# SPEC-002: Pipeline suara

1. **Normalisasi**: angka, uang, tanggal, jam, singkatan, satuan. `Rp5.000` -> `lima ribu rupiah`. Singkatan dieja per huruf (`NPWP` -> `én pé wé pé`) bila tanpa vokal atau terdaftar; `KUR` dan `SIM` tetap dibaca sebagai kata. `say_as` menang atas aturan otomatis.
2. **Sintesis**: satu versi per baris; bila juri menolak, ulang dengan tempo berbeda, paling banyak N (ADR-003). Model ada di balik satu interface agar bisa diganti.
3. **Juri** (M2; semua potongan didengarkan sekaligus dalam jendela 28 detik):
   - Salah ucap: speech-to-text kecil, dibandingkan dengan teks ternormalisasi (CER).
   - Cacat: clipping, senyap janggal, durasi tidak wajar.
   - Kecocokan arahan: nada, energi, dan durasi pada kata yang ditekankan; tempo; nada akhir kalimat tanya.
   - Versi salah ucap dibuang dulu, sisanya diurutkan menurut kecocokan arahan.
4. **Pemoles** (M3): perubahan kecil pada nada, durasi, dan energi. Dilewati bila versi terpilih sudah cocok. Preset ada di `dsp.py`; yang paling jauh (nada +4 semitone, durasi +-15%, tenaga x1,5) dinilai pemilik "lumayan".
5. **Sambung**: samakan loudness, beri jeda, fade pendek, tulis WAV.

## Batas
- Juri menyaring yang buruk; ia tidak mengukur naturalness. Bobot juri disetel dari pilihan manusia di uji buta.
- STT bisa salah sendiri. Ambang CER dikalibrasi dengan rekaman manusia.
- Semua versi gagal: kembalikan yang terbaik dengan status `periksa`, jangan diam-diam `ok`.

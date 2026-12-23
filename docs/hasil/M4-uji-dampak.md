# Uji dampak dalang (2026-12-23), tiket 015
Skrip: `eval/dampak.py`, naskah: `eval/dampak_naskah.py`, bukti mentah: `docs/hasil/bukti/`. Laptop i5-10300H.
A = Supertonic polos satu suara, B = suara per tokoh, C = dalang lengkap. 20 potongan cerita, 12 kalimat penekanan.

## Ukuran otomatis (bukan penilaian enak didengar)
| | A | B | C |
|---|---|---|---|
| CER rata-rata (Whisper small) | 0,3% | 0,8% | 0,9% |
| Sebaran nada (semitone) | 4,4 | 5,4 | 5,4 |
| Alat menebak kata yang ditekankan | 4/12 | - | 9/12 |

- Kata tetap jelas setelah diolah.
- Sebaran nada naik karena suara tokoh berganti; emosi (C) tidak menambahnya dibanding B.
- Penebak penekanan mengukur nada, tenaga, dan durasi, yaitu hal yang memang diubah DSP. Jadi ini bukti sinyalnya ada, bukan bukti pendengar menangkapnya. Sampel 12 kalimat, satu suara (F1).

## Penilaian telinga (1 pendengar, 64 soal)
| Uji | Hasil | Batas | Putusan |
|---|---|---|---|
| C lawan A (Supertonic polos) | menang 14, seri 2, kalah 4 = 75% | 75% | berdampak, tepat di batas |
| C lawan B (suara tokoh saja) | menang 11, kalah 9 = 55% | 75% | belum terbukti |
| Tebak penekanan | C 7/12 (58%), A 5/12 (42%) | 70% dan +30 poin | belum terbukti |

- Paket lengkap lebih disukai daripada polos, tetapi tambahan emosi dan penekanan di atas suara tokoh belum terbukti. B lawan A tidak diuji langsung.
- Penekanan: jawaban sama untuk versi polos dan dalang di 9 dari 12 kalimat. Alat mendeteksi 9/12, telinga 7/12.
- Petunjuk saja (dilihat sesudahnya, sampel sangat kecil), C lawan B menurut emosi yang ada di potongan: panik 3/3, sedih 3/4, marah 2/4, senang 2/4, tenang 3/6, takut 1/4.
- Berlaku untuk satu pendengar dan arahan buatan Claude Opus.

## Terkait: WER di MiniMax TTS-Multilingual-Test-Set (Indonesia, 100 kalimat)
Skrip: `eval/wer_minimax.py`. Mesin dan normalisasi, tanpa juri. Penilai Whisper small, jadi tidak setara dengan angka laporan lain (Whisper large-v3).
Semua 4,18%; F1 1,96% (42/50 sempurna); M3 6,40% (22/50 sempurna). Kalimat F1 dan M3 berbeda, jadi penyebabnya belum tentu suara.

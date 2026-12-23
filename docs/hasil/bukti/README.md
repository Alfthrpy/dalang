# Bukti evaluasi
Data mentah di balik angka di README. Audio dan bobot model tidak ikut di repo; audionya bisa dibuat ulang.

| Folder | Jenis | Isi | Hitung ulang |
|---|---|---|---|
| `uji-dampak/` | manusia + otomatis | `jawaban-pendengar-1.json` (64 jawaban, nama disamarkan), `kunci.json`, `ukuran.json` (CER, nada, penebak penekanan) | `uv run python eval/dampak.py skor docs/hasil/bukti/uji-dampak` |
| `wer-minimax/` | otomatis | jumlah kata salah per kalimat, 100 kalimat | `uv run python eval/wer_minimax.py rangkum docs/hasil/bukti/wer-minimax/hasil.json` |
| `juri-n-versi/` | otomatis | 50 kalimat, 2 versi, CER dan keputusan juri | laporan: `../M2-juri.md` |

Uji buta pemilihan model (Supertonic lawan Pocket, 8 : 2) hanya tersimpan sebagai ringkasan di `../M0-ukur-model.md`; jawaban mentahnya tidak disimpan.

## Ikut uji buta
Jangan buka `kunci.json` atau `eval/dampak_naskah.py` dulu. Setelah model terpasang:
```sh
for i in 0 1 2 3; do uv run python eval/dampak.py buat $i & done; wait
uv run python eval/dampak.py susun
uv run python eval/dampak.py nilai   # buka http://127.0.0.1:8765
```
Butuh 4 core dan beberapa menit; 64 soal, bisa dicicil. Urutan soal diacak ulang tiap `susun`, jadi kirim `kunci.json` bersama jawabanmu (keduanya di `out/dampak/`).

## Sumber
Kalimat WER: [MiniMax TTS-Multilingual-Test-Set](https://huggingface.co/datasets/MiniMaxAI/TTS-Multilingual-Test-Set) (CC BY-SA 4.0). Teksnya tidak disalin ke sini; kolom `i` adalah nomor baris mulai dari 0.

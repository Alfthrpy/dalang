# ADR-003: juri sebagai penyaring, bukan pemilih di antara banyak versi
Status: diterima (2026-12-22)

## Konteks
Taruhan di PLAN: model kecil mencoba beberapa kali lalu dipilih yang terbaik. Data `docs/hasil/M2-juri.md`: variasi antar-seed Supertonic hampir nol, jadi tidak ada yang bisa dipilih.

## Keputusan
- Satu versi per baris; ulang (paling banyak 3, tempo diubah) hanya bila juri menolak.
- Juri memakai `base`, dikonfirmasi `small` bila curiga.
- Naskah user tidak boleh diubah demi lolos juri.

## Akibat
- Juri menangkap salah ucap, tetapi tidak menambah ekspresi. Ide utama PLAN **tidak terbukti** untuk ekspresi.
- Keluhan "dialog tokoh datar" tetap ada setelah M2. Jalur yang tersisa: poles DSP (percobaan `eval/akting_dsp.py`, menunggu telinga pemilik) atau model yang bisa dilatih (Pocket, CC-BY; Supertonic hanya merilis ONNX).

## Temuan uji LLM (DeepSeek v4.1 Flash lewat opencode, 1 tugas)
Panggilan tool valid sejak pertama, tetapi tidak bertanya dulu dan mengubah kata-kata naskah agar lolos juri. Aturan dipindah ke deskripsi `speak`; belum diuji ulang.

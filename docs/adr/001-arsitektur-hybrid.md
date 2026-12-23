# ADR-001: LLM sutradara, model kecil, juri
Status: diterima (2026-12-22)

## Keputusan
- Antarmuka MCP; LLM pemanggil mengatur ekspresi, server tidak memanggil LLM.
- Suara dari model neural kecil di CPU, dengan beberapa versi per kalimat dan juri otomatis.
- Python dengan `uv`.

## Alternatif yang ditolak
- Formant synthesis: semua bisa dikontrol, tetapi warna suaranya robotik.
- Unit selection: butuh 1-2 jam rekaman khusus dan sambungannya terdengar pada kalimat baru.
- Training dari nol: butuh data belasan jam dan GPU. Fine-tune disimpan sebagai cadangan M0.

## Kandidat model (dipilih di tiket 002)
Semua angka klaim sumbernya, belum diukur sendiri.

| | Supertonic 3 | Pocket TTS Indonesian |
|---|---|---|
| Indonesia | resmi, 1 dari 31 bahasa | fine-tune komunitas, 502 jam data |
| Kecepatan | RTF 0,012-0,023 di CPU M4 Pro (halaman versi 1.2.1) | RTF 0,60-1,09 di VPS 2 vCPU (README Laras) |
| Lisensi | bobot OpenRAIL-M (ada larangan pemakaian tertentu), kode contoh MIT | bobot CC-BY-4.0, data LEMAS CC-BY-4.0, contoh suara CC0 |

Sumber: https://huggingface.co/mlx-community/supertonic-3 , https://pypi.org/project/supertonic/1.2.1/ , https://huggingface.co/anak10thn/pocket-tts-indonesian , https://github.com/Urdemonlord/laras-tts

Hasil ukur sendiri: `docs/hasil/M0-ukur-model.md`.

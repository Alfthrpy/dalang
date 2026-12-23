<p align="center"><img src="docs/assets/banner.svg" alt="dalang: LLM menyutradarai, CPU yang bersuara" width="820"></p>

<p align="center">
  <b>Text-to-speech bahasa Indonesia untuk agen AI. Tiap tokoh punya suara, tanpa GPU, tanpa API berbayar.</b>
</p>

<p align="center">
  <img alt="Python 3.12-3.13" src="https://img.shields.io/badge/python-3.12_|_3.13-3776AB?logo=python&logoColor=white">
  <img alt="MCP server" src="https://img.shields.io/badge/MCP-server-e9a23b">
  <img alt="Jalan di CPU" src="https://img.shields.io/badge/jalan_di-CPU-2ea44f">
  <a href="LICENSE"><img alt="Lisensi kode MIT" src="https://img.shields.io/badge/kode-MIT-blue"></a>
</p>

<p align="center">
  <a href="#mulai-cepat">Mulai cepat</a> ·
  <a href="#cara-kerja">Cara kerja</a> ·
  <a href="#hasil-evaluasi">Evaluasi</a> ·
  <a href="#rencana">Rencana</a>
</p>

> **English:** dalang is an MCP server for Indonesian text-to-speech that runs on CPU. Your LLM acts as the director, choosing a voice for each character plus emotion, emphasis, and pacing, while a small local model does the speaking. In an early blind test with one listener, dalang scored 75% against the plain base model. The documentation is in Indonesian.

Dalam pertunjukan wayang, satu dalang menghidupkan semua tokoh. Di sini LLM kamu dalangnya: ia membaca naskah, membagi peran, dan memberi arahan. Model kecil di komputermu yang bersuara.

```json
{
  "lines": [
    { "text": "Air sungai naik dengan cepat.", "pace": "cepat" },
    { "text": "\"Cepat naik ke atap! Sekarang!\"", "voice": "M1", "emotion": "panik", "emphasis": ["sekarang"] },
    { "text": "Mereka berlari tanpa menoleh." }
  ]
}
```

Hasilnya satu file WAV dan laporan per baris, jadi LLM tahu baris mana yang perlu diperbaiki.

## Fitur

- **Suara per tokoh.** Ada 10 suara. Dialog dan keterangan dalam satu kalimat dipisah otomatis: `"Lari!" teriak Raka.` dibaca dua suara.
- **Arahan per baris.** Emosi, penekanan kata, tempo, jeda, dan ejaan ucap. Semuanya opsional kecuali teks.
- **Juri salah ucap.** Whisper mendengarkan hasilnya, mengulang baris yang mencurigakan, lalu menandainya bila tetap ragu.
- **Revisi satu baris.** Ganti satu dialog tanpa membuat ulang seluruh cerita.
- **Paham tulisan Indonesia.** `Rp185.000`, `pukul 06.45`, `dll`, dan singkatan seperti `NPWP` dieja otomatis.
- **Bertanya dulu.** Untuk naskah berperan, agen diminta menanyakan kebutuhanmu sebelum membuat audio.
- **Lokal.** Setelah model diunduh, naskah diproses di komputermu. Server ini tidak memanggil LLM mana pun.

## Mulai cepat

Butuh [uv](https://docs.astral.sh/uv/) dan sekitar 1 GB ruang untuk model.

```sh
git clone https://github.com/Alfthrpy/dalang && cd dalang
uv sync

# model suara
uvx --from huggingface_hub hf download supertone-oss-archive/supertonic-3 \
  --revision aafc6e32416a594460b32413efc49d7fe4ce6d46 --local-dir models/supertonic-3

# juri
for m in base small; do
  uvx --from huggingface_hub hf download Systran/faster-whisper-$m --local-dir models/whisper-$m
done
```

**Claude Code**

```sh
claude mcp add dalang -- uv run --quiet --directory /path/ke/dalang dalang
```

**Klien MCP lain**

```json
{
  "mcpServers": {
    "dalang": {
      "command": "uv",
      "args": ["run", "--quiet", "--directory", "/path/ke/dalang", "dalang"]
    }
  }
}
```

Lalu minta saja:

> Bacakan cerita ini. Raka anak laki-laki yang penakut, neneknya tenang.

WAV tersimpan di `out/renders/`.

## Cara kerja

```mermaid
flowchart LR
    A[Naskah] --> B[LLM kamu<br/>sutradara]
    B -->|speak| C[Normalisasi teks]
    C --> D[Supertonic 3<br/>di CPU]
    D --> E[Emosi dan<br/>penekanan]
    E --> F{Juri<br/>Whisper}
    F -->|curiga| D
    F -->|lolos| G[WAV + laporan]
    G -->|revise_line| B
```

| Tool | Kegunaan |
|---|---|
| `set_brief` | Mencatat kebutuhan user dan suara tiap tokoh |
| `speak` | Membacakan 1-20 baris menjadi satu WAV |
| `revise_line` | Membuat ulang satu baris |
| `list_voices` | Daftar suara dan emosi |

Skema lengkap ada di [SPEC-001](docs/specs/SPEC-001-mcp-tool.md).

<details>
<summary><b>Pengaturan lewat environment variable</b></summary>

| Variabel | Bawaan | Arti |
|---|---|---|
| `DALANG_VERSIONS` | `3` | Batas percobaan bila juri menolak; `0` mematikan penilaian juri |
| `DALANG_STEPS` | `8` | Langkah sintesis; `5` lebih cepat |
| `DALANG_THREADS` | `2` | Jumlah thread model |
| `DALANG_OUT_DIR` | `out/renders` | Tempat WAV |
| `DALANG_MODEL_DIR` | `models/supertonic-3` | Tempat model |

</details>

## Hasil evaluasi

Kami mengukur apakah lapisan dalang benar-benar menambah sesuatu di atas model dasarnya. Aturan menang dikunci sebelum audio dibuat, dan yang gagal ikut ditulis.

**Uji buta** (1 pendengar, posisi diacak, seri dihitung setengah)

| Uji | Skor | Batas | Putusan |
|---|---|---|---|
| dalang lengkap lawan Supertonic polos, 20 cerita | **75%** | 75% | ✅ Berdampak, tepat di batas |
| dalang lengkap lawan suara tokoh saja, 20 cerita | 55% | 75% | ❌ Belum terbukti |
| Menebak kata yang ditekankan, 12 kalimat | 58% (polos 42%) | 70% dan unggul 30 poin | ❌ Belum terbukti |

Jadi paket lengkapnya lebih disukai, tetapi emosi dan penekanan **belum terbukti** menambah nilai di atas pergantian suara tokoh.

**Ukuran otomatis**

| | Supertonic polos | Suara tokoh saja | dalang lengkap |
|---|---|---|---|
| Salah huruf (CER, Whisper small) | 0,3% | 0,8% | 0,9% |
| Sebaran nada | 4,4 semitone | 5,4 | 5,4 |

**Kecepatan** (i5-10300H, 2 thread di 1 core, narasi)

| | Waktu proses / durasi audio |
|---|---|
| 8 langkah, tanpa juri | 0,80 |
| 8 langkah, dengan juri (bawaan) | 1,13 |
| 5 langkah, dengan juri | 0,90 |

Dialog berpotongan pendek lebih lambat daripada angka ini.

Hitung ulang skor uji buta dari data mentah, tanpa mengunduh model:

```sh
uv run python eval/dampak.py skor docs/hasil/bukti/uji-dampak
```

Metode dan batasannya: [laporan uji dampak](docs/hasil/M4-uji-dampak.md) · [bukti mentah](docs/hasil/bukti/) · [ukuran model](docs/hasil/M0-ukur-model.md) · [juri](docs/hasil/M2-juri.md)

## Batasan

- Emosi adalah olahan nada, tempo, tenaga, dan gaya suara, bukan akting penuh. Menangis, tertawa, dan berbisik tidak dijanjikan.
- Suara laki-laki `M3` perlu diwaspadai: salah katanya 6,4%, dibanding 2,0% pada `F1`. Kalimat ujinya berbeda, jadi penyebabnya belum pasti.
- Juri bisa salah dengar, terutama pada nama dan istilah asing.
- Supertonic sudah diarsipkan pembuatnya. Bobotnya masih tersedia, tetapi tidak dikembangkan lagi.
- Belum diuji di VM 2 vCPU yang menjadi target.

## Rencana

- [ ] Penekanan yang lebih terdengar: jeda dan peredaman kata sekitar ([tiket 016](tickets/016-penekanan-terdengar.md))
- [ ] Emosi marah, sedih, dan tenang lewat gaya suara ([tiket 014](tickets/014-gaya-suara-emosi.md))
- [ ] Uji buta dengan minimal 5 pendengar dan LLM kecil sebagai sutradara ([tiket 010](tickets/010-uji-akhir.md))
- [ ] Pemasangan di VM kecil ([tiket 011](tickets/011-vm.md))

## Ikut mengembangkan

```sh
uv run pytest
```

Tes yang membutuhkan model dilewati bila modelnya belum diunduh. Mulai dari [rencana](docs/plans/PLAN.md), [keputusan arsitektur](docs/adr/), dan [daftar tiket](tickets/README.md).

Bantuan yang paling dibutuhkan sekarang adalah **telinga**. Buat audionya dan ikuti uji buta di komputermu dengan langkah di [panduan bukti](docs/hasil/bukti/README.md).

## Lisensi dan etika

Kode dalang berlisensi [MIT](LICENSE). Bobot Supertonic 3 tidak termasuk di repo ini dan memakai [OpenRAIL-M](https://huggingface.co/supertone-oss-archive/supertonic-3/blob/main/LICENSE), yang memuat larangan pemakaian tertentu; baca sebelum memakai atau menyebarkannya.

Beri tahu pendengar bahwa suaranya buatan mesin. Jangan memakainya untuk menyamar sebagai orang lain.

## Terima kasih

[Supertonic](https://github.com/supertone-oss-archive/supertonic) · [faster-whisper](https://github.com/SYSTRAN/faster-whisper) · [WORLD / pyworld](https://github.com/JeremyCCHsu/Python-Wrapper-for-World-Vocoder) · [Model Context Protocol](https://modelcontextprotocol.io)

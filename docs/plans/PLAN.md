# Rencana

## Masalah
TTS besar terdengar bagus tetapi butuh GPU atau API berbayar. TTS kecil jalan di CPU tetapi sering datar, dan pemanggilnya hampir tidak bisa mengatur intonasi.

## Ide
    LLM pemanggil (sutradara) -> MCP `speak` -> normalisasi teks
      -> model kecil membuat N versi per kalimat -> juri memilih
      -> pemoles DSP -> sambung -> WAV + laporan per kalimat -> LLM merevisi

Taruhannya: model kecil yang boleh mencoba beberapa kali lalu dipilih bisa menutup sebagian jarak dengan model besar. Ini **belum terbukti**; M0 dan M2 mengujinya.

## Target
VM 2 vCPU, 16 GB RAM, tanpa GPU. LLM minimal: sekelas DeepSeek V4.1 Flash. Angka di bawah usulan awal, dikunci setelah M0.

| Ukuran | Target |
|---|---|
| Waktu proses / durasi audio (RTF), termasuk juri | <= 1,0 |
| RAM puncak | <= 6 GB |
| Uji buta lawan TTS besar, narasi dan percakapan | dipilih >= 40% (50% = setara) |
| Pendengar menebak kata yang ditekankan | >= 70% |
| Panggilan tool valid oleh LLM minimal | >= 95% dari 30 tugas |

Setara untuk emosi kuat (menangis, tertawa, berbisik) tidak dijanjikan.

## Milestone
| M | Isi | Selesai bila |
|---|---|---|
| M0 | Uji model: kecepatan, RAM, uji buta | Model dasar dipilih di ADR, atau pindah jalur |
| M1 | MCP minimal: `speak`, `list_voices` | LLM menghasilkan WAV benar dari teks biasa |
| M2 | Juri dan N versi | Uji buta: N versi mengalahkan 1 versi |
| M3 | Penekanan, jeda, pemoles DSP, `revise_line`, `set_brief` | Target penekanan tercapai |
| M4 | Uji LLM minimal dan uji buta akhir | Semua target terukur |
| M5 | Pasang di VM | Target performa tercapai di VM asli |

## Gerbang M0
- Lolos: minimal satu model dengan RTF <= 0,3 untuk satu versi di 2 core, dan suaranya layak menurut pemilik.
- Cepat tetapi datar: buat rencana fine-tune (sewa GPU sekali untuk training, inference tetap CPU).
- Bagus tetapi lambat: pakai satu versi saja, atau turunkan target kecepatan.
- Tidak ada yang layak: berhenti dan tinjau ulang target, jangan lanjut ke M1.

## Bukan cakupan (untuk sekarang)
Bahasa selain Indonesia, percakapan realtime, UI web, training dari nol, kloning suara.

## Risiko
- Semua versi sama-sama datar, sehingga juri tidak menolong: terlihat di tiket 007.
- Model tidak punya kontrol emosi: dicek di tiket 001; field `emotion` hanya menjanjikan yang terbukti bekerja.
- DSP berlebihan membuat suara robotik: batasi besar perubahan.
- 2 vCPU di VM lebih lambat dari 2 core laptop: ukur ulang di M5, lebih awal bila VM tersedia.
- Lisensi membatasi pemakaian komersial.

## Keputusan pemilik (2026-12-22)
1. Proyek akan dibuka sebagai open source. Model dan data berlisensi non-komersial dihindari, karena membatasi pemakai proyek ini.
2. Pembanding uji buta: ElevenLabs dan Gemini TTS.
3. Satu suara dulu; beberapa tokoh ditunda. Dilonggarkan hari yang sama: satu narator sebagai default, suara tokoh per baris boleh.
4. Pemakaian utama: bercerita. Keluhan pemilik: dialog tokoh kurang hidup; pelafalan sudah mengikuti tanda baca.
5. Agen pemakai harus bertanya lalu menyesuaikan; tool tidak mengunci satu gaya.

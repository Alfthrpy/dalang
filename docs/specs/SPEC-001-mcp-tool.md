# SPEC-001: Tool MCP

Prinsip: `lines` berisi teks saja sudah harus menghasilkan audio yang wajar. Arahan lain memperbaiki, bukan syarat.

## `speak`
```json
{
  "voice": "default",
  "lines": [
    { "text": "Kamu yakin mau pergi sekarang?", "emotion": "khawatir",
      "emphasis": ["sekarang"], "pace": "lambat", "pause_after_ms": 400 },
    { "text": "Ya sudah, hati-hati di jalan." }
  ]
}
```

| Field | Aturan |
|---|---|
| `text` | wajib, satu kalimat, maksimal 300 karakter |
| `voice` | suara untuk baris ini (tokoh cerita); default suara di tingkat atas |
| `emotion` | `netral` (default), `takut`, `tenang`, `panik`, `senang`, `sedih`, `marah`; olahan DSP, bukan kontrol model, kecuali `senang` (alias `semangat`): campuran gaya suara lalu nada dikembalikan ke nada khas suara itu (tiket 014). Nilai lain menjadi `netral` dengan peringatan |
| `emphasis` | maksimal 2 kata, harus ada di `text` |
| `pace` | `lambat`, `normal` (default), `cepat` |
| `pause_after_ms` | 0-3000; default dari tanda baca |
| `say_as` | opsional, `{"kata": "ejaan"}` untuk nama atau istilah asing |

Maksimal 20 baris per panggilan. Teks panjang dipecah pemanggil menjadi beberapa panggilan.

Bila satu baris bersuara tokoh berisi kutipan dan keterangan (`"Lari!" teriak Raka.`), server memisahnya: kutipan dibaca suara tokoh, sisanya suara narator.

## Hasil
```json
{
  "render_id": "r_8f2a",
  "audio": "out/r_8f2a.wav",
  "duration_ms": 4200,
  "lines": [
    { "index": 0, "status": "ok" },
    { "index": 1, "status": "periksa",
      "problem": "terdengar 'hati di jalan'",
      "suggestion": "ubah pace menjadi lambat" }
  ]
}
```
`audio` berupa path pada stdio dan URL sementara pada HTTP. Sebelum M2, `status` hanya melaporkan kegagalan teknis.

## `revise_line`
Masukan `render_id`, `index`, dan `changes` berisi field yang berubah (`null` = kembali ke default). Hanya baris itu yang dibuat ulang; hasilnya render baru, yang lama tetap ada.

## `list_voices`
Nama suara, deskripsi singkat, dan emosi yang didukung.

## Kesalahan
- Pesan menyebut baris, field, dan cara memperbaikinya, misalnya: `lines[0].emphasis: "nanti" tidak ada di text`.
- Kesalahan ringan tidak menggagalkan panggilan: emosi tak dikenal menjadi `netral` dengan peringatan.

## Bertanya sebelum membuat
`speak` menolak naskah berperan (ada kutipan, `emotion`, atau suara tokoh) sebelum `set_brief` dipanggil. Narasi polos tidak ditahan.
`set_brief(user_answer, purpose?, mood?, characters?)`: `user_answer` kosong mengembalikan daftar pertanyaan tanpa menyimpan. `characters` memetakan nama tokoh ke suara. Brief berlaku selama proses server hidup.
Batasan: agen bisa mengisi `user_answer` dengan karangan; pintu ini mendorong bertanya, tidak membuktikannya.

## Transport
stdio dulu. Streamable HTTP dengan token mulai M5.

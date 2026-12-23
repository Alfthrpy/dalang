# ADR-002: Supertonic 3 sebagai model dasar
Status: diterima sementara (2026-12-22); lanjut ke M1 lewat cabang "bagus tetapi lambat"

## Keputusan
Supertonic 3 menjadi model dasar. Pocket Indonesian tidak dilanjutkan.

## Alasan
- Menang uji buta seimbang 8 : 2.
- RAM lebih kecil (0,5 GB lawan 1,2 GB) dan jumlah langkah bisa ditukar dengan kecepatan.
- Rentang nada lebih lebar.

## Yang belum terjawab
- Apakah suaranya sudah layak, bukan sekadar lebih baik dari Pocket. Pemilik belum menjawab.
- Uji buta memakai 8 langkah; RTF-nya 0,40-0,64, di atas gerbang 0,3. Versi 5 langkah belum dinilai telinga.
- Penekanan kontras lemah.
- Lisensi OpenRAIL-M: larangan pemakaian harus diteruskan ke pengguna proyek.
- Apakah fine-tune mungkin: belum dicek apakah kode training atau bobot yang bisa dilatih tersedia (yang dirilis berkas ONNX).

## Gerbang M0
Pemilik menilai pelafalan sudah sesuai, bercerita masih kurang di dialog tokoh, lalu meminta lanjut sesuai milestone. RTF 5 langkah: 0,28 di 2 core fisik, 0,45 di 2 thread 1 core. Diambil cabang "bagus tetapi lambat: pakai satu versi". Default server tetap 8 langkah, karena hanya itu yang sudah didengar pemilik.
Pembanding ElevenLabs dan Gemini belum dijalankan (belum ada API key).

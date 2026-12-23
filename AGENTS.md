# AGENTS.md: dalang

TTS bahasa Indonesia berbentuk MCP server. LLM pemanggil menjadi sutradara (emosi, penekanan, jeda), model kecil di CPU yang bersuara.

## Baca dulu
1. `docs/plans/PLAN.md`: milestone, target, gerbang.
2. `docs/specs/`: perilaku yang harus dipenuhi.
3. `docs/adr/`: keputusan dan alasannya.
4. `tickets/README.md`: ambil tiket teratas yang belum selesai.
5. File terbaru di `docs/sessions/`: posisi terakhir.

## Cara kerja
- Satu tiket dalam satu waktu. Jangan melewati gerbang M0.
- Selesai berarti acceptance criteria terbukti lewat test atau perintah yang dijalankan.
- Kualitas suara dinilai telinga manusia. Agen tidak boleh menyatakan "terdengar natural" dari metrik saja.
- Angka klaim pembuat model dan angka hasil ukur sendiri selalu dibedakan.
- Keputusan arsitektur baru dicatat di `docs/adr/`.
- Tiap hari kerja: isi `logs/`. Akhir sesi: isi `docs/sessions/`.

## Aturan wajib
- Harus jalan tanpa GPU. Uji performa dibatasi 2 core.
- Server tidak memanggil LLM. LLM pemanggil yang mengarahkan.
- Skema tool harus bisa dipakai LLM kecil: datar, enum pendek, semua selain teks opsional.
- Cek lisensi model dan dataset sebelum dipakai; catat di ADR.
- Kloning suara hanya dengan izin pemilik suara.
- Bobot model dan audio hasil tidak di-commit.

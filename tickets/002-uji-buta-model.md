# 002: Uji buta dan pilih model
Status: blocked
Spec: SPEC-003

## Acceptance criteria
- [x] Pembanding TTS besar dipilih pemilik: ElevenLabs dan Gemini TTS
- [ ] Audio pembanding untuk 10 kalimat tersedia
- [x] Halaman atau skrip uji buta siap, kunci jawaban terpisah
- [x] Pemilik selesai menilai 10 kalimat (kandidat kecil; pembanding besar belum)
- [ ] Keputusan gerbang M0 ditulis di ADR-002
- [ ] Angka target di PLAN dikunci

## Catatan
Butuh: 001 dan telinga pemilik.

Halaman: `out/uji-buta/index.html` (dibuat `eval/uji_buta.py`), baru berisi dua kandidat. Kunci: `out/kunci-uji-buta.json`, jangan dibuka sebelum menilai. Pembanding besar belum ada.
Putaran 2: Supertonic 8 : 2, lihat ADR-002. Sisa: jawaban "layak atau tidak" dan pembanding ElevenLabs serta Gemini.
Blocked: pembanding butuh `.env` berisi API key dari pemilik. Tidak menahan M1.

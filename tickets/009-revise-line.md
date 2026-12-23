# 009: revise_line
Status: done
Spec: SPEC-001

## Acceptance criteria
- [x] Hanya baris yang diubah dibuat ulang
- [x] Render lama tetap ada
- [x] Render lama dibersihkan menurut batas umur atau ukuran

## Catatan
`src/dalang/store.py`; 30 render terakhir disimpan. Tes: `tests/test_revise.py`. Belum dicoba oleh LLM.

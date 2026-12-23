# 003: Scaffold MCP dan skema
Status: done
Spec: SPEC-001

## Acceptance criteria
- [x] Project `uv` dengan MCP SDK, jalan lewat stdio
- [x] `speak` dan `list_voices` terdaftar dengan skema SPEC-001
- [x] Test: tiap kesalahan menyebut baris, field, dan perbaikannya
- [x] Test: emosi tak dikenal menjadi netral dengan peringatan

## Catatan
Skema di `src/dalang/script.py`, server di `server.py`. Tes: `tests/test_script.py`, `tests/test_mcp.py`.

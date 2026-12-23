# 005: speak dari ujung ke ujung
Status: done
Spec: SPEC-001, SPEC-002

## Acceptance criteria
- [x] Model terpilih ada di balik satu interface
- [x] Beberapa baris disambung dengan jeda dan loudness rata
- [x] Dipanggil dari satu klien MCP sungguhan dan menghasilkan WAV
- [x] Model dimuat sekali, bukan tiap panggilan

## Catatan
Klien MCP: SDK resmi lewat stdio (`tests/test_mcp.py`) dan perintah di `.mcp.json`. Belum dicoba dengan LLM sungguhan.

# API Contract AnterinDong

Acuan tunggal: **ANTERINDONG - MASTER API REFERENCE v1.3** (25 November 2026), dokumen PDF proyek.

Draf lama "API Contract v0.1" sudah **tidak berlaku** dan digantikan dokumen tersebut.
Perubahan endpoint, field, atau format wajib lewat Backend Coordinator, lalu dicatat di Decision Log.

Catatan implementasi Backend:
- Format error: `{"detail": {"code", "message"}}` (bagian 17). `details` per field ditambahkan hanya pada error validasi 422.
- Bentuk response sukses mengikuti contoh di dokumen untuk tiap endpoint.
- Cek keberadaan endpoint: `python -m scripts.check_contract`.

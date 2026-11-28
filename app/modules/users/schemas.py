"""Schema Pydantic (request/response) modul users.

TUGAS HAFIZH. Acuan:
- Master API Reference v1.3 bagian 4 (bentuk data user: id, name, email, role)
- Model User: app/modules/users/models.py (JANGAN diubah)
- Contoh gaya penulisan: app/modules/locations/schemas.py

Aturan:
- Nama field persis seperti di model/API (snake_case).
- Password / password_hash TIDAK BOLEH muncul di schema response manapun.
- Jangan membuat endpoint baru. Schema ini hanya disiapkan sebagai bentuk data user
  yang konsisten untuk dipakai modul lain.
"""
from pydantic import BaseModel, ConfigDict


# CONTOH (sudah diisi): data user yang aman ditampilkan. Mirip UserOut di auth/schemas.py.
class UserRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)  # supaya bisa dibuat langsung dari objek User

    id: int
    name: str
    email: str
    role: str  # CUSTOMER | DRIVER | ADMIN


# TODO 1: buat class UserBrief  -> hanya field: id (int), name (str)
#         (dipakai untuk menampilkan ringkas "siapa" di order / driver application,
#          lihat DriverApplicationUser di app/modules/drivers/schemas.py sebagai contoh)
#         Jangan lupa model_config = ConfigDict(from_attributes=True)

"""Logika bisnis modul users. Router hanya memanggil fungsi di sini.

TUGAS HAFIZH: fungsi bantu untuk mengambil data user.
Acuan gaya kode: app/modules/auth/service.py (lihat get_me dan cara memakai select/db.scalar).

Aturan:
- Jangan ubah auth/service.py, itu milik Sava.
- Email di database disimpan huruf kecil; untuk mencari, ubah dulu jadi huruf kecil.
- Jika user tidak ada, kembalikan None (biarkan pemanggil yang memutuskan error-nya).
"""
from sqlalchemy.orm import Session

from app.modules.users.models import User


# CONTOH (sudah diisi): ambil user berdasarkan id
def get_user_by_id(db: Session, user_id: int) -> User | None:
    return db.get(User, user_id)


# TODO 2: get_user_by_email(db: Session, email: str) -> User | None
#         petunjuk: db.scalar(select(User).where(User.email == email.strip().lower()))
#         (jangan lupa: from sqlalchemy import select)

# TODO 3: is_active_driver(db: Session, user_id: int) -> bool
#         True jika user ada, is_active == True, dan role == "DRIVER".
#         (cukup cek kolom di tabel users; JANGAN membuat aturan baru soal approval,
#          itu sudah diurus require_approved_driver di core/security.py)

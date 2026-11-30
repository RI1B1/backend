"""Logika bisnis modul users. Router hanya memanggil fungsi di sini.

TUGAS HAFIZH: fungsi bantu untuk mengambil data user.
Acuan gaya kode: app/modules/auth/service.py (lihat get_me dan cara memakai select/db.scalar).

Aturan:
- Jangan ubah auth/service.py, itu milik Sava.
- Email di database disimpan huruf kecil; untuk mencari, ubah dulu jadi huruf kecil.
- Jika user tidak ada, kembalikan None (biarkan pemanggil yang memutuskan error-nya).
"""
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.security import Role
from app.modules.users.models import User


# CONTOH (sudah diisi): ambil user berdasarkan id
def get_user_by_id(db: Session, user_id: int) -> User | None:
    return db.get(User, user_id)


def get_user_by_email(db: Session, email: str) -> User | None:
    """Mengambil user berdasarkan email yang dinormalisasi (huruf kecil)."""
    return db.scalar(select(User).where(User.email == email.strip().lower()))


def is_active_driver(db: Session, user_id: int) -> bool:
    """Mengembalikan True jika user ada, aktif (is_active=True), dan berperan DRIVER."""
    user = get_user_by_id(db, user_id)
    return user is not None and bool(user.is_active) and user.role == Role.DRIVER.value

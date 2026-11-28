"""Tes modul users (model dan service).

TUGAS TAMBAHAN HAFIZH. Acuan gaya: tests/test_role_guard.py dan tests/conftest.py.
Fixture yang boleh dipakai: db_session, make_user (lihat conftest.py).
Jalankan:  python -m pytest tests/test_users.py -q
"""
from app.modules.users.models import User


# CONTOH (sudah diisi): user baru otomatis CUSTOMER dan INACTIVE
def test_default_role_dan_availability(db_session):
    user = User(name="Budi", email="budi@mail.ugm.ac.id", password_hash="hash-palsu")
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    assert user.role == "CUSTOMER"
    assert user.availability_status == "INACTIVE"
    assert user.is_active is True


# TODO U4: test_get_user_by_id_ada(make_user, db_session)
#          buat user pakai make_user(), panggil service.get_user_by_id, pastikan id sama
#          (import: from app.modules.users import service)

# TODO U5: test_get_user_by_id_tidak_ada(db_session)
#          service.get_user_by_id(db_session, 999999) harus None

# TODO U6: test_email_unik_tidak_peduli_huruf_besar(db_session)
#          simpan "a@mail.ugm.ac.id", lalu coba simpan "A@mail.ugm.ac.id"
#          -> harus IntegrityError (pytest.raises, lalu db_session.rollback())
#          (import: import pytest; from sqlalchemy.exc import IntegrityError)

# TODO U7: test_role_tidak_valid_ditolak(db_session)
#          catatan: SQLite di tes TIDAK selalu menegakkan CheckConstraint.
#          Kalau tesnya tidak gagal seperti yang diharapkan, TULIS temuanmu sebagai komentar
#          di sini dan tanya Zack. Jangan memaksa tes jadi hijau.

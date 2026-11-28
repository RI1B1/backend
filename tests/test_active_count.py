"""Tes GET /api/v1/drivers/active-count.

TUGAS HAFIZH. Acuan gaya: tests/test_admin.py dan tests/test_driver_guard.py.
Jalankan:  python -m pytest tests/test_active_count.py -q
Selama TODO 1 dan 2 belum diisi, tes TODO 5-8 akan GAGAL. Itu normal, tandanya tes bekerja.
"""
from datetime import datetime, timezone

from app.modules.drivers.models import DriverApplication
from tests.helpers import auth_header  # noqa: F401  (dipakai setelah TODO 3-8 diisi)

URL = "/api/v1/drivers/active-count"


def _make_driver(db, make_user, *, status="APPROVED", availability="ACTIVE"):
    """Bantu: buat user DRIVER dengan application + availability tertentu."""
    driver = make_user("DRIVER")
    driver.availability_status = availability
    reviewer = make_user("ADMIN") if status != "PENDING" else None
    db.add(
        DriverApplication(
            user_id=driver.id,
            status=status,
            reviewed_by=reviewer.id if reviewer else None,
            reviewed_at=datetime.now(timezone.utc) if reviewer else None,
        )
    )
    db.commit()
    return driver


# CONTOH (sudah diisi): tanpa login harus 401
def test_tanpa_login_ditolak(client):
    assert client.get(URL).status_code == 401


# TODO 3: test_customer_bisa_akses(client, make_user)
#         login sebagai CUSTOMER (headers=auth_header(user.id, "CUSTOMER")),
#         status 200 dan "active_driver_count" ada di res.json()

# TODO 4: test_tidak_ada_driver_hasilnya_nol(client, make_user)
#         tanpa driver sama sekali -> res.json()["active_driver_count"] == 0

# TODO 5: test_driver_approved_dan_active_dihitung(client, db_session, make_user)
#         pakai _make_driver(db_session, make_user)  -> hasilnya 1

# TODO 6: test_driver_inactive_tidak_dihitung(...)
#         _make_driver(..., availability="INACTIVE")  -> hasilnya 0

# TODO 7: test_driver_pending_atau_rejected_tidak_dihitung(...)
#         coba status="PENDING" lalu status="REJECTED" -> keduanya 0

# TODO 8: test_dua_driver_aktif_dihitung_dua(...)
#         buat 2 driver APPROVED+ACTIVE dan 1 driver INACTIVE -> hasilnya 2

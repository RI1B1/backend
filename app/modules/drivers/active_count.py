"""GET /api/v1/drivers/active-count  (Master API Reference v1.3 bagian 9.1)

TUGAS HAFIZH. File ini BARU dan berdiri sendiri, jadi tidak menyentuh kode orang lain.

Yang diminta dokumen:
- Mengembalikan jumlah Driver aktif:  {"active_driver_count": 5}
- Driver DIHITUNG jika: role DRIVER  DAN  application status APPROVED  DAN  availability ACTIVE
- Boleh diakses semua pengguna yang sudah login. Belum login -> 401.
- TIDAK ada lokasi driver, GPS, tracking, atau ETA.

Contoh gaya kode:
- query hitung driver aktif : app/modules/admin/service.py, fungsi get_summary (bagian active_drivers)
- bentuk respons "polos"     : app/modules/admin/schemas.py (AdminSummaryResponse)
- router tipis               : app/modules/admin/router.py
"""
from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy import func, select  # noqa: F401  (dipakai setelah TODO 1 diisi)
from sqlalchemy.orm import Session

from app.core.constants import DriverApplicationStatus  # noqa: F401
from app.core.security import CurrentUser, Role, get_current_user  # noqa: F401
from app.db.session import get_db
from app.modules.drivers.models import DriverApplication  # noqa: F401
from app.modules.users.models import User  # noqa: F401

# Prefix "/drivers" (JAMAK) sengaja beda dari router lama "/driver" (tunggal).
router = APIRouter(prefix="/drivers", tags=["Driver"])


# CONTOH (sudah diisi): bentuk respons sesuai dokumen
class ActiveDriverCountResponse(BaseModel):
    active_driver_count: int


def count_active_drivers(db: Session) -> int:
    """Hitung driver aktif.

    TODO 1: ganti `return 0` dengan query hitung. Petunjuk:
      - hitung jumlah User yang berbeda (func.count(func.distinct(User.id)))
      - join ke DriverApplication lewat DriverApplication.user_id == User.id
      - syarat (where):
            User.is_active.is_(True)
            User.role == Role.DRIVER.value
            User.availability_status == "ACTIVE"
            DriverApplication.status == DriverApplicationStatus.APPROVED.value
      - bungkus dengan db.scalar(...) dan tambahkan `or 0` supaya tidak pernah None
      Lihat contoh nyata di app/modules/admin/service.py (cari "active_drivers").
    """
    return 0  # TODO 1: hapus baris ini setelah query dibuat


# CONTOH (sudah diisi): decorator dan dependency login
@router.get("/active-count", response_model=ActiveDriverCountResponse)
def get_active_driver_count(
    db: Session = Depends(get_db),
    _: CurrentUser = Depends(get_current_user),  # wajib login -> otomatis 401 jika tidak
):
    # TODO 2: kembalikan ActiveDriverCountResponse(active_driver_count=<hasil count_active_drivers>)
    #         Router harus tipis: cukup panggil count_active_drivers(db), tanpa query di sini.
    return ActiveDriverCountResponse(active_driver_count=0)  # TODO 2: ganti angka 0

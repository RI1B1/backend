"""Format respons standar. SEMUA endpoint wajib memakai helper di sini.

Error mengikuti API Reference v1.3 bagian 17 (bentuk kedua):
    {"detail": {"code": "...", "message": "...", "details": ...}}   (details hanya jika ada)
Bentuk response SUKSES ditentukan per endpoint oleh API Reference v1.3 (bukan dibungkus seragam).
Helper ok()/paginated() hanya boleh dipakai jika contoh response endpoint itu memang berbentuk
{"success": ..., "data": ...}; selain itu kembalikan bentuk persis seperti di dokumen.
"""
from typing import Any, Generic, Sequence, TypeVar

from pydantic import BaseModel

T = TypeVar("T")


class Meta(BaseModel):
    page: int
    limit: int
    total: int


class SuccessResponse(BaseModel, Generic[T]):
    success: bool = True
    data: T | None = None
    meta: Meta | None = None


class ErrorDetail(BaseModel):
    code: str
    message: str
    details: Any | None = None


class ErrorResponse(BaseModel):
    detail: ErrorDetail


def ok(data: Any = None) -> dict:
    """Respons sukses biasa."""
    return {"success": True, "data": data}


def paginated(items: Sequence[Any], page: int, limit: int, total: int) -> dict:
    """Respons sukses untuk daftar, lengkap dengan meta."""
    return {
        "success": True,
        "data": list(items),
        "meta": {"page": page, "limit": limit, "total": total},
    }


def fail(code: str, message: str, details: Any = None) -> dict:
    body: dict[str, Any] = {"code": code, "message": message}
    if details is not None:
        body["details"] = details
    return {"detail": body}

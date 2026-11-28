"""Logika bisnis modul chat (API Reference v1.3 bagian 10 dan 16). Router hanya memanggil fungsi di sini.

Aturan:
- Hanya Customer pemilik order dan Driver yang ditugaskan pada order itu. Admin bukan pihak chat.
- Teks saja, 1-2000 karakter.
- Order COMPLETED atau CANCELLED: chat read-only (membaca boleh, mengirim 409).
- Chat tersedia setelah order diterima Driver (PRD 6.8): mengirim pada order OPEN ditolak 409.
"""
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.constants import OrderStatus, is_final
from app.core.errors import (
    AppException,
    ConflictError,
    ErrorCode,
    ForbiddenError,
    NotFoundError,
)
from app.core.security import CurrentUser
from app.modules.chat.models import ChatMessage
from app.modules.chat.schemas import ChatMessageCreate
from app.modules.orders.models import Order

MAX_MESSAGE_LENGTH = 2000


def _get_order_for_chat(db: Session, order_id: int, user: CurrentUser) -> Order:
    order = db.get(Order, order_id)
    if order is None:
        raise NotFoundError(ErrorCode.ORDER_NOT_FOUND, "Order tidak ditemukan.")
    # Akses ditentukan oleh relasi pada order, bukan oleh role: customer_id atau driver_id yang ditugaskan.
    if user.id not in (order.customer_id, order.driver_id):
        raise ForbiddenError(
            ErrorCode.ORDER_ACCESS_DENIED,
            "Kamu tidak berhak mengakses chat order ini.",
        )
    return order


def _to_dict(message: ChatMessage) -> dict:
    return {
        "id": message.id,
        "order_id": message.order_id,
        "sender_id": message.sender_id,
        "message": message.message,
        "created_at": message.created_at,
    }


def get_order_messages(db: Session, order_id: int, user: CurrentUser) -> dict:
    """Ambil semua pesan order, terlama lebih dulu. Tetap bisa dibaca setelah order selesai/dibatalkan."""
    _get_order_for_chat(db, order_id, user)
    rows = db.scalars(
        select(ChatMessage)
        .where(ChatMessage.order_id == order_id)
        .order_by(ChatMessage.created_at, ChatMessage.id)
    ).all()
    return {"messages": [_to_dict(row) for row in rows]}


def send_order_message(
    db: Session,
    order_id: int,
    user: CurrentUser,
    payload: ChatMessageCreate,
) -> dict:
    order = _get_order_for_chat(db, order_id, user)

    if is_final(order.status):
        raise ConflictError(
            ErrorCode.CHAT_CLOSED,
            "Chat sudah tidak dapat digunakan karena order sudah selesai atau dibatalkan.",
        )
    if order.status == OrderStatus.OPEN.value:
        raise ConflictError(
            ErrorCode.CHAT_CLOSED,
            "Chat tersedia setelah order diterima Driver.",
        )

    text = payload.message.strip()
    if not text:
        raise AppException(
            ErrorCode.VALIDATION_ERROR,
            "Data yang dikirim tidak valid.",
            details=[{"field": "message", "message": "Pesan tidak boleh kosong."}],
            status_code=422,
        )

    message = ChatMessage(order_id=order.id, sender_id=user.id, message=text)
    db.add(message)
    db.commit()
    db.refresh(message)
    return {"message": "Pesan berhasil dikirim", "data": _to_dict(message)}

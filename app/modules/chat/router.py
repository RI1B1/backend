"""Router chat (API Reference v1.3 bagian 10). Logika ada di service.py."""
from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.core.security import CurrentUser, Role, require_role
from app.db.session import get_db

from . import service
from .schemas import ChatMessageCreate, ChatMessageListResponse, ChatMessageSendResponse

router = APIRouter(prefix="/orders", tags=["Chat"])

# Admin bukan pihak chat (PRD 6.8). Kepemilikan order dicek di service.
chat_users = require_role(Role.CUSTOMER, Role.DRIVER)


@router.get(
    "/{order_id}/messages",
    response_model=ChatMessageListResponse,
    summary="Mengambil daftar pesan chat order",
)
def get_messages(
    order_id: int,
    db: Session = Depends(get_db),
    current_user: CurrentUser = Depends(chat_users),
):
    return service.get_order_messages(db, order_id, current_user)


@router.post(
    "/{order_id}/messages",
    response_model=ChatMessageSendResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Mengirim pesan chat baru",
)
def send_message(
    order_id: int,
    payload: ChatMessageCreate,
    db: Session = Depends(get_db),
    current_user: CurrentUser = Depends(chat_users),
):
    return service.send_order_message(db, order_id, current_user, payload)

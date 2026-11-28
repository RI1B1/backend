"""Schema chat. Bentuk response mengikuti API Reference v1.3 bagian 10."""
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class ChatMessageCreate(BaseModel):
    message: str = Field(
        ...,
        min_length=1,
        max_length=2000,
        description="Isi pesan teks (1 - 2000 karakter)",
    )


class ChatMessageResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    order_id: int
    sender_id: int
    message: str
    created_at: datetime


class ChatMessageListResponse(BaseModel):
    """GET /orders/{order_id}/messages -> {"messages": [...]}"""

    messages: list[ChatMessageResponse]


class ChatMessageSendResponse(BaseModel):
    """POST /orders/{order_id}/messages -> {"message": "...", "data": {...}}"""

    message: str
    data: ChatMessageResponse

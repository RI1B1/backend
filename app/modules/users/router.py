"""Router modul users (disiapkan untuk api_router; belum ada endpoint /users/* di kontrak v1.3)."""

from fastapi import APIRouter

router = APIRouter(prefix="/users", tags=["Users"])

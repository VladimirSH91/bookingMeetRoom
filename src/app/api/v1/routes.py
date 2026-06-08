from fastapi import APIRouter

from .user import user_router
from .rooms import room_router

router = APIRouter()

router.include_router(user_router)
router.include_router(room_router)

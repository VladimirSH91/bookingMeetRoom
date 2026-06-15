from fastapi import APIRouter

from .user import user_router
from .rooms import room_router
from .booking import booking_router
from .slot import slot_router
from .availability import availability_router

router = APIRouter()

router.include_router(user_router)
router.include_router(room_router)
router.include_router(booking_router)
router.include_router(slot_router)
router.include_router(availability_router)

from fastapi import APIRouter, HTTPException, Depends
from fastapi.security import OAuth2PasswordBearer

from sqlalchemy.ext.asyncio import AsyncSession

from schemes import SlotCreate
from repositories import SlotRepository, RoomRepository
from service import SlotService
from db.database import get_async_session

slot_router = APIRouter()


@slot_router.get('/slots')
async def get_all_slots(db_session: AsyncSession = Depends(get_async_session)):
    slot_repo = SlotRepository(db_session=db_session)
    result = await slot_repo.get_all()
    return result


@slot_router.get("/slots")
async def get_all_slots(session: AsyncSession = Depends(get_async_session)):
    slot_repo = SlotRepository(session)
    room_repo = RoomRepository(session)
    service = SlotService(slot_repo, room_repo)
    return await service.get_slots_with_booking_info()

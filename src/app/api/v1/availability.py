from fastapi import APIRouter, Depends, HTTPException, Query
from datetime import date
from typing import List

from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.ext.asyncio import AsyncSession

from repositories import BookingRepository, SlotRepository, UserRepository
from service import BookingService, UserService
from db.database import get_async_session


availability_router = APIRouter()
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/login/")


@availability_router.get("/availability")
async def get_room_availability(
    target_date: date = Query(..., description="Дата в формате YYYY-MM-DD"),
    current_user=Depends(oauth2_scheme),
    db_session: AsyncSession=Depends(get_async_session)
):
    booking_repo = BookingRepository(db_session)
    slot_repo = SlotRepository(db_session)
    user_repo = UserRepository(db_session)

    service = BookingService(
        booking_repository=booking_repo,
        slot_repository=slot_repo,
        user_repository=user_repo
    )
    user_service = UserService(user_repo)

    user = await user_service.get_current_user(current_user)
    if not user:
        raise HTTPException(status_code=401, detail="Invalid token")

    result = await service.get_room_availability(target_date, user.role)
    return result

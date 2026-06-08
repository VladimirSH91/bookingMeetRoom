from fastapi import APIRouter, HTTPException, Depends
from fastapi.security import OAuth2PasswordBearer

from sqlalchemy.ext.asyncio import AsyncSession

from schemes import BookingCreate
from service import BookingService
from repositories import BookingRepository 
from db.database import get_async_session

booking_router = APIRouter()
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")

@booking_router.post(("/bookings"), status_code=200)
async def create_booking(data: BookingCreate,
                         db_session: AsyncSession=Depends(get_async_session)):
    async with db_session.begin():
        booking_repo = BookingRepository(db_session=db_session)
        service = BookingService(booking_repository=booking_repo)
        booking = await service.create_booking(data)
    return booking

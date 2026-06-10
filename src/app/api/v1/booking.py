from fastapi import APIRouter, HTTPException, Depends, status
from fastapi.security import OAuth2PasswordBearer

from sqlalchemy.ext.asyncio import AsyncSession

from schemes import BookingCreate
from service import BookingService, UserService
from repositories import BookingRepository, SlotRepository, UserRepository
from db.database import get_async_session

booking_router = APIRouter()
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/login/")


@booking_router.get('/bookings/')
async def get_all(current_user = Depends(oauth2_scheme),
                  db_session: AsyncSession=Depends(get_async_session)):
    booking_repo = BookingRepository(db_session=db_session)
    user_repo = UserRepository(db_session=db_session)
    slot_repo = SlotRepository(db_session=db_session)
    booking_service = BookingService(booking_repository=booking_repo, slot_repository=slot_repo, user_repository=user_repo)
    booking = await booking_repo.get_all()
    print(booking)
    return booking


@booking_router.get('/booking')
async def get_all_with_room_and_slot(current_user = Depends(oauth2_scheme),
                  db_session: AsyncSession=Depends(get_async_session)):
    booking_repo = BookingRepository(db_session=db_session)
    user_repo = UserRepository(db_session=db_session)
    slot_repo = SlotRepository(db_session=db_session)
    booking_service = BookingService(booking_repository=booking_repo, slot_repository=slot_repo, user_repository=user_repo)
    result = await booking_service.get_all_with_room_and_slot()
    return result

@booking_router.post("/bookings", status_code=200)
async def create_booking(booking_data: BookingCreate,
                        current_user = Depends(oauth2_scheme),
                        db_session: AsyncSession = Depends(get_async_session)):
    async with db_session.begin():
        booking_repo = BookingRepository(db_session)
        slot_repo = SlotRepository(db_session)
        user_repo = UserRepository(db_session)
        service = BookingService(booking_repo, slot_repo, user_repo)
        user_service = UserService(user_repo)
        user = await user_service.get_current_user(current_user)
        if user is None:
            raise HTTPException(status_code=401, detail="Invalid token or user not found")
        print(user.id)
    
        booking = await service.book_slot(
            slot_id=booking_data.slot_id,
            user_id=user.id,
            booking_time=booking_data.booking_time
        )
    return booking


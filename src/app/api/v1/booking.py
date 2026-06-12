from uuid import UUID

from fastapi import APIRouter, HTTPException, Depends
from fastapi.security import OAuth2PasswordBearer

from sqlalchemy.ext.asyncio import AsyncSession

from schemes import BookingCreate
from service import BookingService, UserService
from repositories import BookingRepository, SlotRepository, UserRepository
from models import UserRole
from db.database import get_async_session

booking_router = APIRouter()
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/login/")


@booking_router.get('/bookings/')
async def get_all(current_user = Depends(oauth2_scheme),
                  db_session: AsyncSession=Depends(get_async_session)):
    booking_repo = BookingRepository(db_session=db_session)
    user_repo = UserRepository(db_session=db_session)
    slot_repo = SlotRepository(db_session=db_session)
    booking_service = BookingService(
        booking_repository=booking_repo,
        slot_repository=slot_repo,
        user_repository=user_repo
    )
    
    user_service = UserService(user_repo)
    user = await user_service.get_current_user(current_user)
    if user is None:
        raise HTTPException(status_code=401, detail="Invalid token or user not found")
    
    if user.role == UserRole.ADMIN:
        booking = await booking_repo.get_all()
    else:
        booking = await booking_repo.get_by_user_id(user.id)
    
    return booking


@booking_router.get('/booking')
async def get_all_with_room_and_slot(current_user = Depends(oauth2_scheme),
                  db_session: AsyncSession=Depends(get_async_session)):
    booking_repo = BookingRepository(db_session=db_session)
    user_repo = UserRepository(db_session=db_session)
    slot_repo = SlotRepository(db_session=db_session)
    booking_service = BookingService(
        booking_repository=booking_repo,
        slot_repository=slot_repo,
        user_repository=user_repo
    )
    
    user_service = UserService(user_repo)
    user = await user_service.get_current_user(current_user)
    if user is None:
        raise HTTPException(status_code=401, detail="Invalid token or user not found")
    
    if user.role == UserRole.ADMIN:
        result = await booking_service.get_all_with_room_and_slot()
    else:
        result = await booking_service.get_my_bookings_with_room_and_slot(user.id)
    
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
    
        booking = await service.book_slot(
            slot_id=booking_data.slot_id,
            user_id=user.id,
            booking_time=booking_data.booking_time
        )
    return booking


@booking_router.delete('/booking/{booking_id}')
async def delete_booking(booking_id: UUID, 
                         current_user = Depends(oauth2_scheme),
                         db_session: AsyncSession = Depends(get_async_session)):
    async with db_session.begin():
        booking_repo = BookingRepository(db_session=db_session)
        slot_repo = SlotRepository(db_session)
        user_repo = UserRepository(db_session)
        service = BookingService(booking_repo, slot_repo, user_repo)
        booking = await service.get_booking_by_id(booking_id)
        if booking is None:
            raise HTTPException()
    
        user_service = UserService(user_repo)
        user = await user_service.get_current_user(current_user)

        if user is None:
            raise HTTPException(status_code=401, detail="Invalid or missing authentication")
        
        if user.role != UserRole.ADMIN and user.id != booking.user_id:
            raise HTTPException(status_code=403, detail="Not authorized to delete this booking")
    
        await service.delete_booking(booking_id=booking_id)


@booking_router.get('/my-bookings')
async def get_my_booking(
    current_user=Depends(oauth2_scheme),
    db_session: AsyncSession=Depends(get_async_session)
):
    booking_repo = BookingRepository(db_session=db_session)
    slot_repo = SlotRepository(db_session)
    user_repo = UserRepository(db_session)
    service = BookingService(booking_repo, slot_repo, user_repo)

    user_service = UserService(user_repo)
    user = await user_service.get_current_user(current_user)
    if user is None:
        raise HTTPException(status_code=401, detail="Invalid token or user not found")
    
    result = await service.get_my_bookings_with_room_and_slot(user.id)
    return result

from fastapi import APIRouter, HTTPException, Depends, status
from fastapi.security import OAuth2PasswordBearer

from sqlalchemy.ext.asyncio import AsyncSession

from schemes import RoomCreate
from service import RoomService
from repositories import RoomRepository

from db.database import get_async_session
from api.v1.user import get_current_user

room_router = APIRouter()
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/login/")


@room_router.post('/rooms/', status_code=200)
async def create_room(data: RoomCreate, 
                      current_user = Depends(oauth2_scheme),
                      db_session: AsyncSession=Depends(get_async_session)):
    async with db_session.begin():
        room_repo = RoomRepository(db_session=db_session)
        service = RoomService(room_repository=room_repo)
        room = await service.create_room(data)
    return room


@room_router.get('/rooms/', status_code=200)
async def get_all_rooms(current_user = Depends(oauth2_scheme),
                        db_session: AsyncSession=Depends(get_async_session)):
    async with db_session.begin():
        room_repo = RoomRepository(db_session=db_session)
        service = RoomService(room_repository=room_repo)
        rooms = await service.get_all_rooms()
    return rooms

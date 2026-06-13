from fastapi import APIRouter, Depends
from fastapi.security import OAuth2PasswordBearer

from sqlalchemy.ext.asyncio import AsyncSession

from service import RoomService
from repositories import RoomRepository
from db.database import get_async_session

room_router = APIRouter()
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/login/")


@room_router.get('/rooms/', status_code=200)
async def get_all_rooms(
    current_user=Depends(oauth2_scheme),
    db_session: AsyncSession=Depends(get_async_session)):
        room_repo = RoomRepository(db_session=db_session)
        service = RoomService(room_repository=room_repo)
        rooms = await service.get_all_rooms()
        return rooms

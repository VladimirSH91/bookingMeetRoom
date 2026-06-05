from fastapi import APIRouter, HTTPException, Depends

from sqlalchemy.ext.asyncio import AsyncSession

from schemes import UserRequest
from service import UserService
from repositories import UserRepository
from db.database import get_async_session

user_router = APIRouter()


@user_router.post('/users/', status_code=200)
async def create_user(data: UserRequest, 
                      password: str,
                      db_session: AsyncSession=Depends(get_async_session)):
    async with db_session.begin():
        user_repo = UserRepository(db_session=db_session)
        service = UserService(user_repository=user_repo)
        user = await service.create_user(data, password)
    return user

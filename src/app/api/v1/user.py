from fastapi import APIRouter, HTTPException, Depends
from fastapi.security import OAuth2PasswordBearer

from sqlalchemy.ext.asyncio import AsyncSession

from schemes import UserRequest
from service import UserService
from repositories import UserRepository
from db.database import get_async_session

user_router = APIRouter()
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")


@user_router.post('/users/', status_code=200)
async def create_user(data: UserRequest, 
                      password: str,
                      db_session: AsyncSession=Depends(get_async_session)):
    async with db_session.begin():
        user_repo = UserRepository(db_session=db_session)
        service = UserService(user_repository=user_repo)
        user = await service.create_user(data, password)
    return user


@user_router.post('/users/authorization/', status_code=200)
async def authorization_user(username: str, 
                            password: str,
                            db_session: AsyncSession=Depends(get_async_session)):
    async with db_session.begin():
        user_repo = UserRepository(db_session=db_session)
        service = UserService(user_repository=user_repo)
        user = await service.authorization_user(username, password)
    if not user:
        raise HTTPException(status_code=401, detail='Invalid username or password')
    return user


@user_router.get('/users/{token}')
async def get_current_user(token: str, db_session: AsyncSession=Depends(get_async_session)):
    user_repo = UserRepository(db_session=db_session)
    user_service = UserService(user_repository=user_repo)
    user = await user_service.get_current_user(token)
    return user


@user_router.get('/users/', status_code=200)
async def get_all_users(db_session: AsyncSession = Depends(get_async_session)):
    """Функция не предусмотрена ТЗ, однако позволяет просмотреть все созданные в БД записи"""
    user_repo = UserRepository(db_session=db_session)
    result = await user_repo.get_all()
    return result

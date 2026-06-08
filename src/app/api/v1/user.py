from fastapi import APIRouter, HTTPException, Depends, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm

from sqlalchemy.ext.asyncio import AsyncSession

from schemes import UserRequest, UserResponce
from service import UserService
from repositories import UserRepository
from db.database import get_async_session
from auth import create_access_token, verify_token

user_router = APIRouter()
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/login/")



@user_router.post('/users/', status_code=200)
async def create_user(data: UserRequest, 
                      db_session: AsyncSession=Depends(get_async_session)):
    async with db_session.begin():
        user_repo = UserRepository(db_session=db_session)
        service = UserService(user_repository=user_repo)
        user = await service.create_user(data)
    return user


@user_router.post('/login/', status_code=200)
async def login(form_data: OAuth2PasswordRequestForm=Depends(), 
                db_session: AsyncSession=Depends(get_async_session)):
    user_repo = UserRepository(db_session=db_session)
    service = UserService(user_repository=user_repo)
    user = await service.authorization_user(form_data.username, form_data.password)
    if not user:
        raise HTTPException(status_code=401, detail='Invalid username or password')
    access_token = create_access_token(data={"sub": user.username})
    return {"access_token": access_token, "token_type": "bearer"}


@user_router.get('/users/{token}')
async def get_current_user(token: str, 
                           db_session: AsyncSession=Depends(get_async_session)):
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

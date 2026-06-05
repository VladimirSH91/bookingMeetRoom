from repositories import UserRepository
from schemes import UserRequest
from .sequrity import verify_password

from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

class UserService:
    def __init__(self, user_repository: UserRepository):
        self.user_repository = user_repository

    async def create_user(self, user_data: UserRequest, password: str):
        user_dict = user_data.model_dump()
        print(user_dict)
        hashed = pwd_context.hash(password)
        user_dict["hashed_password"] = hashed
        user = await self.user_repository.create(user_dict)
        return user
    
    async def authenticate_user(self, username: str, password: str):
        user = await self.user_repository.get_by_username(username)
        if not user or not verify_password(password, user['hashed_password']):
            return None
        return user

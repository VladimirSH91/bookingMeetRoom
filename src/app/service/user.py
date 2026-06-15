from uuid import UUID
from pwdlib import PasswordHash

from repositories import UserRepository
from schemes import UserRequest
from .sequrity import get_password_hash
from auth import verify_token

password_hash = PasswordHash.recommended()

class UserService:
    def __init__(self, user_repository: UserRepository):
        self.user_repository = user_repository

    async def create_user(self, user_data: UserRequest):
        user_dict = user_data.model_dump()
        hashed = get_password_hash(user_data.password)
        user_dict["hashed_password"] = hashed
        user_dict.pop('password')
        user = await self.user_repository.create(user_dict)
        return user
    
    async def authorization_user(self, username: str, password: str):
        user = await self.user_repository.get_by_username(username)
        if not user or not user.hashed_password:
            return None
        return user

    async def get_current_user(self, token: str):
        payload = verify_token(token)
        if payload is None:
            return None
        username = payload.get("sub")
        if username is None:
            return None
        user = await self.user_repository.get_by_username(username)
        return user

    async def get_user_by_id(self, user_id: UUID):
        user = await self.user_repository.get_by_id(user_id)
        if not user:
            return None
        return user

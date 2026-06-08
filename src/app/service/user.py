from uuid import UUID
from pwdlib import PasswordHash

from repositories import UserRepository
from schemes import UserRequest
from .sequrity import verify_password, get_password_hash
from auth import create_access_token, verify_token

password_hash = PasswordHash.recommended()

class UserService:
    def __init__(self, user_repository: UserRepository):
        self.user_repository = user_repository

    async def create_user(self, user_data: UserRequest, password: str):
        user_dict = user_data.model_dump()
        hashed = get_password_hash(password)
        user_dict["hashed_password"] = hashed
        user = await self.user_repository.create(user_dict)
        return user
    
    async def authorization_user(self, username: str, password: str):
        user = await self.user_repository.get_by_username(username)
        saved_hash = user.hashed_password
        if not user or not verify_password(password, saved_hash):
            return None

        if user:
            token = create_access_token({"sub": str(user.id), "role": user.role.value})
        
        return (user, token)

    async def get_current_user(self, token: str):
        user = verify_token(token)

        return user

    async def get_user_by_id(self, user_id: UUID):
        user = await self.user_repository.get_by_id(user_id)
        if not user:
            return None
        return user

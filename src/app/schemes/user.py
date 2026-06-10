from typing import Optional
from uuid import UUID
from pydantic import BaseModel, Field

from models.user import UserRole


class UserBase(BaseModel):
    username: str
    password: str
    role: UserRole = UserRole.EMPLOYEE


class UserRequest(UserBase):
    pass


class UserUpdate(BaseModel):
    name: Optional[str] = Field(None)
    role: Optional[UserRole] = Field(None)


class UserResponce(BaseModel):
    id: UUID
    is_active: bool

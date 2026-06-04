from typing import Optional
from datetime import date, time
from uuid import UUID
from pydantic import BaseModel, Field

from models.user import UserRole


class UserBase(BaseModel):
    name: str
    role: UserRole


class UserRequest(UserBase):
    pass


class UserUpdate(BaseModel):
    name: Optional[str] = Field(None)
    role: Optional[UserRole] = Field(None)


class UserResponce(UserBase):
    id: UUID
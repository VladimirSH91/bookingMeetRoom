from typing import Optional
from uuid import UUID
from pydantic import BaseModel, ConfigDict, Field


class RoomBase(BaseModel):
    name: str
    capacity: int


class RoomCreate(RoomBase):
    pass


class RoomUpdate(BaseModel):
    name: Optional[str] = Field(None)
    capacity: Optional[int] = Field(None)

class RoomResponce(RoomBase):
    id: UUID
    model_config = ConfigDict(from_attributes=True)

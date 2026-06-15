from typing import Optional, List
from uuid import UUID
from pydantic import BaseModel, ConfigDict, Field

from .slot import SlotAvailabilityResponse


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

class RoomAvailabilityResponse(BaseModel):
    room_id: UUID
    room_name: str
    capacity: int
    slots: List[SlotAvailabilityResponse]

    model_config = ConfigDict(from_attributes=True)

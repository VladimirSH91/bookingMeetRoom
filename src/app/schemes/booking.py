from datetime import date
from typing import Optional
from uuid import UUID
from pydantic import BaseModel, Field


class BookingBase(BaseModel):
    room_id: UUID
    slot_id: UUID
    #user_id: UUID
    booking_time: date


class BookingCreate(BookingBase):
    pass


class BookingUpdate(BaseModel):
    room_id: Optional[UUID] = Field(None)
    slot_id: Optional[UUID] = Field(None)
    #user_id: Optional[UUID] = Field(None)
    booking_time: Optional[date] = Field(None)


class BookingResponse(BookingBase):
    id: UUID
    
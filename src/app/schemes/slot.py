from typing import Optional, List
from datetime import date, time
from uuid import UUID
from pydantic import BaseModel, ConfigDict, Field


class SlotBase(BaseModel):
    room_id: UUID
    day: date
    start_time: time
    end_time: time
    is_active: bool


class SlotCreate(SlotBase):
    pass


class SlotUpdate(SlotBase):
    room_id: Optional[UUID] = Field(None)
    day: Optional[date] = Field(None)
    start_time: Optional[time] = Field(None)
    end_time: Optional[time] = Field(None)
    is_active: Optional[bool] = Field(None)
    

class SlotResponce(SlotBase):
    id: UUID


class SlotBulkCreate(BaseModel):
    room_ids: List[UUID] 
    time_intervals: List[tuple[time, time]]
    start_date: date
    end_date: date
    is_active: bool = True
    skip_existing: bool = True

class SlotAvailabilityResponse(BaseModel):
    slot_id: UUID
    start_time: time
    end_time: time
    is_booked: bool
    booked_by_user_id: Optional[UUID] = None

    model_config = ConfigDict(from_attributes=True)
    
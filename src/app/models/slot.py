import uuid
from datetime import time, date
from sqlalchemy import Time, Boolean, ForeignKey, Date, UniqueConstraint, Index
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship, Mapped, mapped_column

from db import Base

class Slot(Base):
    __tablename__ = 'slots'

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), 
                                          primary_key=True, 
                                          default=uuid.uuid4)
    room_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True),
                                               ForeignKey("rooms.id"),
                                               nullable=False)
    day: Mapped[date] = mapped_column(Date, nullable=False)
    start_time: Mapped[time] = mapped_column(Time, nullable=False)
    end_time: Mapped[time] = mapped_column(Time, nullable=False)
    is_booked: Mapped[bool] = mapped_column(Boolean, 
                                            nullable=False, 
                                            default=False)
    __table_args__= (
        UniqueConstraint("room_id", "day", "start_time", "end_time", 
                         name="uq_slot_room_day_time"),
        Index("ix_slot_room_active", "room_id", "is_active"),
    )

    slotTemplate = relationship(argument='SlotTemplate', 
                                back_populates='slot', 
                                cascade="all, delete-orphan")
    room = relationship(argument='room', 
                        back_populates='slot', 
                        cascade="all, delete-orphan")
    
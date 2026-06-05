import uuid
from datetime import time, date
from sqlalchemy import Time, Boolean, ForeignKey, Date, UniqueConstraint, Index
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship, Mapped, mapped_column

from db import Base


class SlotTemplate(Base):
    __tablename__ = 'slot_template'

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), 
                                          primary_key=True, 
                                          default=uuid.uuid4)
    room_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True),
                                               ForeignKey("room.id"),
                                               nullable=False)
    day: Mapped[date] = mapped_column(Date, nullable=False)
    start_time: Mapped[time] = mapped_column(Time, nullable=False)
    end_time: Mapped[time] = mapped_column(Time, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, 
                                            nullable=False, 
                                            default=True)
    
    __table_args__= (
        UniqueConstraint("room_id", "day", "start_time", "end_time", 
                         name="uq_slot_template_room_day_time"),
        Index("ix_slot_template_room_active", "room_id", "is_active"),
    )

    slots = relationship('Slot', 
                            back_populates='slot_template', 
                            cascade='all, delete-orphan')
    room = relationship('Room', back_populates='slot_template')

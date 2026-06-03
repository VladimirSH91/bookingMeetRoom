import uuid
from datetime import time, date
from sqlalchemy import Time, Boolean, ForeignKey, Date, UniqueConstraint, Index
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship, Mapped, mapped_column

from db import Base

class Booking(Base):
    __tablename__ = 'bookings'

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), 
                                          primary_key=True, 
                                          default=uuid.uuid4)
    slot_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True),
                                               ForeignKey("slots.id"),
                                               nullable=False)
    user_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True),
                                               ForeignKey("users.id"),
                                               nullable=False)
    booking_time: Mapped[date] = mapped_column(Date, nullable=False)

    __table_args__ = (
        Index("ix_bookings_user_id_slot_id", "user_id", "slot_id"),
    )

    slot = relationship(argument='Slot', 
                        back_populates='bookings', 
                        cascade="all, delete-orphan")
    user = relationship(argument='User', 
                        back_populates='bookings', 
                        cascade="all, delete-orphan")
    
import uuid
from sqlalchemy import String, Integer
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship, Mapped, mapped_column

from db import Base


class Room(Base):
    __tablename__ = 'room'

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), 
                                          primary_key=True,  
                                          default=uuid.uuid4,
                                          nullable=False)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    capacity: Mapped[int] = mapped_column(Integer, nullable=False)

    slot = relationship(argument='Slot', 
                        back_populates='room', 
                        cascade='all, delete-orphan')
    slot_template = relationship(argument='SlotTemplate', 
                        back_populates='room', 
                        cascade='all, delete-orphan')
    
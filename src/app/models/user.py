import uuid
import enum
from sqlalchemy import Enum
from sqlalchemy import String
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship, Mapped, mapped_column

from db import Base


class UserRole(enum.Enum):
    ADMIN = 'admin'
    EMPLOYEE = 'employee'


class User(Base):
    __tablename__ = 'users'

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), 
                                          primary_key=True,  
                                          default=uuid.uuid4,
                                          nullable=False)
    name: Mapped[str] = mapped_column(String(255), 
                                      nullable=False)
    role: Mapped[UserRole] = mapped_column(Enum(UserRole),
                                           nullable=False, 
                                           default=UserRole.EMPLOYEE)
    bookings = relationship(argument='Booking', 
                            back_populates='user', 
                            cascade='all, delete-orphan')
    
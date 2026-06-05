import uuid
import enum
from sqlalchemy import Enum
from sqlalchemy import String, Boolean
from sqlalchemy.dialects.postgresql import UUID, ENUM as PG_ENUM
from sqlalchemy.orm import relationship, Mapped, mapped_column

from db import Base


class UserRole(enum.Enum):
    ADMIN = 'admin'
    EMPLOYEE = 'employee'


class User(Base):
    __tablename__ = 'user'

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), 
                                          primary_key=True,  
                                          default=uuid.uuid4,
                                          nullable=False)
    username: Mapped[str] = mapped_column(String(255), 
                                      nullable=False)
    hashed_password: Mapped[str] = mapped_column(String(255), 
                                                 nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, 
                                            default=True, 
                                            nullable=False)
    role: Mapped[UserRole] = mapped_column(PG_ENUM(UserRole, 
                                                    name='userrole', 
                                                    create_type=False),
                                           nullable=False, 
                                           default=UserRole.EMPLOYEE)
    bookings = relationship(argument='Booking', 
                            back_populates='user', 
                            cascade='all, delete-orphan')
    
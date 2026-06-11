from uuid import UUID
from typing import Optional
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload, selectinload

from models import Booking, Slot
from .base import BaseRepository


class BookingRepository(BaseRepository):
    def __init__(self, db_session: AsyncSession):
        super().__init__(db_session=db_session, model=Booking)

    async def get_all_with_room_and_slot(self):
        stmt = select(Booking).options(
        joinedload(Booking.slot).joinedload(Slot.room),
        joinedload(Booking.user)
)
        result = await self.db_session.execute(stmt)
        return result.unique().scalars().all()
    
    async def count_bookings_for_slot(self, slot_id: UUID) -> int:
        """Сколько бронирований уже есть на слот (0 или 1)."""
        stmt = select(func.count()).select_from(self.model).where(self.model.slot_id == slot_id)
        result = await self.db_session.execute(stmt)
        return result.scalar()

    async def get_by_slot_and_user(self, slot_id: UUID, user_id:UUID) -> Optional[Booking]:
        stmt = select(self.model).where(
            self.model.slot_id == slot_id,
            self.model.user_id == user_id
        )
        result = await self.db_session.execute(stmt)
        return result.scalar_one_or_none()
    